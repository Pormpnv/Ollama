//+------------------------------------------------------------------+
//| Hybrid Expert Advisor V1.0                                       |
//| MQL5 Component - Technical Data Collection & Transmission         |
//| Purpose: Collect OHLC, Calculate Murray Math & Pivot              |
//|          Send data to Python Backend via HTTP                     |
//+------------------------------------------------------------------+
#property copyright "2025"
#property link      "https://www.mql5.com"
#property version   "1.00"
#property strict

// Input parameters
input string   g_ServerURL = "http://localhost:5000";  // Python Server URL
input string   g_ServerEndpoint = "/api/analyze";      // API Endpoint
input int      g_Symbol = 0;                            // Symbol index (0 = current)
input ENUM_TIMEFRAMES g_TimeFrame = PERIOD_H1;         // Timeframe
input int      g_ScanPeriod = 20;                       // Lookback period for Murray Math
input bool     g_Debug = true;                          // Debug mode
input bool     g_AutoTrade = true;                      // Enable auto trading
input double   g_LotSize = 0.1;                        // Lot size for trading
input int      g_MinConfidence = 70;                   // Min confidence % to open trade
input bool     g_UseAISLTP = false;                    // Use AI-calculated SL/TP (disabled - AI calculates too wide)
input int      g_ManualStopLoss = 20;                  // Manual SL in pips
input int      g_ManualTakeProfit = 40;                // Manual TP in pips

// Global variables
double         g_Bid, g_Ask, g_Point;
datetime       g_LastRequestTime = 0;
int            g_RequestInterval = 300;  // Request every 5 minutes
string         g_Symbol_Current;
ENUM_ORDER_TYPE g_LastTradeDirection = -1;  // Track last trade direction to avoid duplicates
bool           g_IsInitialized = false;  // Track if we've sent initial data

//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit()
{
   g_Symbol_Current = Symbol();
   g_Point = _Point;
   
   if(g_Debug)
      Print("[INIT] Hybrid EA Started on ", g_Symbol_Current, " TF:", g_TimeFrame);
   
   return(INIT_SUCCEEDED);
}

//+------------------------------------------------------------------+
//| Expert tick function                                             |
//+------------------------------------------------------------------+
void OnTick()
{
   // Get current price
   g_Bid = SymbolInfoDouble(g_Symbol_Current, SYMBOL_BID);
   g_Ask = SymbolInfoDouble(g_Symbol_Current, SYMBOL_ASK);
   
   // Check if it's time to request analysis from Python
   if(TimeCurrent() - g_LastRequestTime >= g_RequestInterval)
   {
      CollectAndSendData();
      g_LastRequestTime = TimeCurrent();
   }
}

//+------------------------------------------------------------------+
//| Collect technical data and send to Python Server                 |
//+------------------------------------------------------------------+
void CollectAndSendData()
{
   // Get OHLC data for current candle
   double open = iOpen(g_Symbol_Current, g_TimeFrame, 0);
   double high = iHigh(g_Symbol_Current, g_TimeFrame, 0);
   double low = iLow(g_Symbol_Current, g_TimeFrame, 0);
   double close = iClose(g_Symbol_Current, g_TimeFrame, 0);
   
   // Only collect historical data on first initialization
   double hist_opens[], hist_highs[], hist_lows[], hist_closes[];
   
   if(!g_IsInitialized)
   {
      // First time: collect 200 candles for comprehensive AI analysis
      ArrayResize(hist_opens, 200);
      ArrayResize(hist_highs, 200);
      ArrayResize(hist_lows, 200);
      ArrayResize(hist_closes, 200);
      
      for(int i = 0; i < 200; i++)
      {
         hist_opens[i] = iOpen(g_Symbol_Current, g_TimeFrame, i);
         hist_highs[i] = iHigh(g_Symbol_Current, g_TimeFrame, i);
         hist_lows[i] = iLow(g_Symbol_Current, g_TimeFrame, i);
         hist_closes[i] = iClose(g_Symbol_Current, g_TimeFrame, i);
      }
      
      if(g_Debug)
         Print("[INIT] Sending initial historical data (200 candles) to AI");
   }
   else
   {
      // Subsequent times: only send current candle (no history)
      ArrayResize(hist_opens, 0);
      ArrayResize(hist_highs, 0);
      ArrayResize(hist_lows, 0);
      ArrayResize(hist_closes, 0);
   }
   
   // Calculate Murray Math
   double murrayHigh = CalculateMurrayHigh(g_ScanPeriod);
   double murrayLow = CalculateMurrayLow(g_ScanPeriod);
   double murrayMid = (murrayHigh + murrayLow) / 2.0;
   
   // Calculate Pivot Point (using Previous Day OHLC)
   double prevDayHigh = iHigh(g_Symbol_Current, PERIOD_D1, 1);
   double prevDayLow = iLow(g_Symbol_Current, PERIOD_D1, 1);
   double prevDayClose = iClose(g_Symbol_Current, PERIOD_D1, 1);
   double pivot = (prevDayHigh + prevDayLow + prevDayClose) / 3.0;
   double support1 = 2 * pivot - prevDayHigh;      // Correct: use previous day high
   double resistance1 = 2 * pivot - prevDayLow;    // Correct: use previous day low
   
   // Calculate RSI
   double rsi14 = 0;
   int rsi_handle = iRSI(g_Symbol_Current, g_TimeFrame, 14, PRICE_CLOSE);
   if(rsi_handle != INVALID_HANDLE)
   {
      double rsi_buffer[];
      CopyBuffer(rsi_handle, 0, 0, 1, rsi_buffer);
      if(ArraySize(rsi_buffer) > 0) rsi14 = rsi_buffer[0];
   }
   
   // Calculate MACD
   double macd_main = 0, macd_signal = 0;
   int macd_handle = iMACD(g_Symbol_Current, g_TimeFrame, 12, 26, 9, PRICE_CLOSE);
   if(macd_handle != INVALID_HANDLE)
   {
      double macd_main_buffer[];
      double macd_signal_buffer[];
      CopyBuffer(macd_handle, 0, 0, 1, macd_main_buffer);
      CopyBuffer(macd_handle, 1, 0, 1, macd_signal_buffer);
      if(ArraySize(macd_main_buffer) > 0) macd_main = macd_main_buffer[0];
      if(ArraySize(macd_signal_buffer) > 0) macd_signal = macd_signal_buffer[0];
   }
   
   // Prepare JSON data
   string jsonData = PrepareJSON(
      open, high, low, close,
      g_Bid, g_Ask,
      hist_opens, hist_highs, hist_lows, hist_closes,
      murrayHigh, murrayMid, murrayLow,
      pivot, support1, resistance1,
      rsi14, macd_main, macd_signal,
      !g_IsInitialized  // send init flag
   );
   
   if(g_Debug)
   {
      if(!g_IsInitialized)
         Print("[SEND] Initial data with 200-candle history (~8 days on H1)");
      else
         Print("[SEND] Update data (current candle only, AI uses stored memory)");
   }
   
   // Send to Python server
   SendToServer(jsonData);
   
   // Mark as initialized after first send
   if(!g_IsInitialized)
      g_IsInitialized = true;
}

//+------------------------------------------------------------------+
//| Calculate Murray Math High                                        |
//+------------------------------------------------------------------+
double CalculateMurrayHigh(int period)
{
   double maxHigh = 0;
   for(int i = 0; i < period; i++)
   {
      double h = iHigh(g_Symbol_Current, g_TimeFrame, i);
      if(h > maxHigh) maxHigh = h;
   }
   return maxHigh;
}

//+------------------------------------------------------------------+
//| Calculate Murray Math Low                                         |
//+------------------------------------------------------------------+
double CalculateMurrayLow(int period)
{
   double minLow = DBL_MAX;
   for(int i = 0; i < period; i++)
   {
      double l = iLow(g_Symbol_Current, g_TimeFrame, i);
      if(l < minLow) minLow = l;
   }
   return minLow;
}

//+------------------------------------------------------------------+
//| Calculate Pivot Point (Previous Day)                              |
//+------------------------------------------------------------------+
double CalculatePivot(int daysBack)
{
   double prevHigh = iHigh(g_Symbol_Current, PERIOD_D1, daysBack);
   double prevLow = iLow(g_Symbol_Current, PERIOD_D1, daysBack);
   double prevClose = iClose(g_Symbol_Current, PERIOD_D1, daysBack);
   
   return (prevHigh + prevLow + prevClose) / 3.0;
}

//+------------------------------------------------------------------+
//| Prepare JSON Data with Optional Historical Context               |
//+------------------------------------------------------------------+
string PrepareJSON(
   double open, double high, double low, double close,
   double bid, double ask,
   double &hist_opens[], double &hist_highs[], double &hist_lows[], double &hist_closes[],
   double murrayHigh, double murrayMid, double murrayLow,
   double pivot, double support1, double resistance1,
   double rsi14, double macd_main, double macd_signal,
   bool send_history = false)
{
   string json = "{\"symbol\":\"" + g_Symbol_Current + "\",";
   json += "\"timestamp\":" + IntegerToString(TimeCurrent()) + ",";
   json += "\"init\":" + (send_history ? "true" : "false") + ",";
   json += "\"ohlc\":{";
   json += "\"open\":" + DoubleToString(open, _Digits) + ",";
   json += "\"high\":" + DoubleToString(high, _Digits) + ",";
   json += "\"low\":" + DoubleToString(low, _Digits) + ",";
   json += "\"close\":" + DoubleToString(close, _Digits) + "},";
   json += "\"price\":{\"bid\":" + DoubleToString(bid, _Digits) + ",\"ask\":" + DoubleToString(ask, _Digits) + "},";
   
   // Add historical data only on first initialization
   if(send_history && ArraySize(hist_opens) > 0)
   {
      json += "\"history\":[";
      for(int i = 0; i < ArraySize(hist_opens); i++)
      {
         if(i > 0) json += ",";
         json += "{\"o\":" + DoubleToString(hist_opens[i], _Digits) + ",";
         json += "\"h\":" + DoubleToString(hist_highs[i], _Digits) + ",";
         json += "\"l\":" + DoubleToString(hist_lows[i], _Digits) + ",";
         json += "\"c\":" + DoubleToString(hist_closes[i], _Digits) + "}";
      }
      json += "],";
   }
   else
   {
      json += "\"history\":[],";  // Empty history for updates
   }
   
   json += "\"murray_math\":{";
   json += "\"high\":" + DoubleToString(murrayHigh, _Digits) + ",";
   json += "\"mid\":" + DoubleToString(murrayMid, _Digits) + ",";
   json += "\"low\":" + DoubleToString(murrayLow, _Digits) + "},";
   json += "\"pivot\":{";
   json += "\"pivot\":" + DoubleToString(pivot, _Digits) + ",";
   json += "\"support1\":" + DoubleToString(support1, _Digits) + ",";
   json += "\"resistance1\":" + DoubleToString(resistance1, _Digits) + "},";
   json += "\"indicators\":{";
   json += "\"rsi14\":" + DoubleToString(rsi14, 2) + ",";
   json += "\"macd_main\":" + DoubleToString(macd_main, 5) + ",";
   json += "\"macd_signal\":" + DoubleToString(macd_signal, 5) + "}";
   json += "}";
   
   return json;
}

//+------------------------------------------------------------------+
//| Send data to Python Server                                       |
//+------------------------------------------------------------------+
void SendToServer(string jsonData)
{
   char request_buffer[];
   char result_buffer[];
   string result_headers = "";
   int response_code = 0;
   
   // Convert string to char array with proper encoding
   int len = StringLen(jsonData);
   ArrayResize(request_buffer, len);
   StringToCharArray(jsonData, request_buffer, 0, len, CP_UTF8);
   
   // Prepare HTTP request
   string url = g_ServerURL + g_ServerEndpoint;
   string headers = "Content-Type: application/json\r\n";
   
   // Send request (proper MQL5 signature)
   int request_id = WebRequest("POST", url, headers, g_RequestInterval, request_buffer, result_buffer, result_headers);
   
   if(request_id != -1)
   {
      // Process response
      string response = CharArrayToString(result_buffer);
      
      if(g_Debug)
         Print("[RESPONSE] Code: 200 Data: ", response);
      
      // Parse and execute trading signal if needed
      if(g_AutoTrade)
      {
         ExecuteTradeSignal(response);
      }
   }
   else
   {
      if(g_Debug)
         Print("[ERROR] Failed to send request to server");
   }
}

//+------------------------------------------------------------------+
//| Execute Trade Signal from Python Response                        |
//+------------------------------------------------------------------+
void ExecuteTradeSignal(string response)
{
   // Parse JSON response with confidence check
   string action = ExtractJSONValue(response, "action");
   string confidenceStr = ExtractJSONValue(response, "confidence");
   int confidence = (int)StringToDouble(confidenceStr);
   
   if(g_Debug)
      Print("[SIGNAL] Action: ", action, " Confidence: ", confidence, "%");
   
   // Check confidence threshold
   if(confidence < g_MinConfidence)
   {
      if(g_Debug)
         Print("[SKIP] Confidence ", confidence, "% below threshold ", g_MinConfidence, "%");
      return;
   }
   
   // Check if we already have open position in same direction
   if(HasOpenPosition(action))
   {
      if(g_Debug)
         Print("[SKIP] Already have open position in ", action, " direction");
      return;
   }
   
   // Extract SL and TP from AI response
   double sl = 0, tp = 0;
   if(g_UseAISLTP)
   {
      string slStr = ExtractJSONValue(response, "stop_loss");
      string tpStr = ExtractJSONValue(response, "take_profit");
      sl = StringToDouble(slStr);
      tp = StringToDouble(tpStr);
   }
   
   if(action == "BUY")
   {
      OpenTrade(ORDER_TYPE_BUY, sl, tp);
      g_LastTradeDirection = ORDER_TYPE_BUY;
   }
   else if(action == "SELL")
   {
      OpenTrade(ORDER_TYPE_SELL, sl, tp);
      g_LastTradeDirection = ORDER_TYPE_SELL;
   }
   else if(action == "HOLD")
   {
      if(g_Debug)
         Print("[SIGNAL] Hold signal received");
   }
}

//+------------------------------------------------------------------+
//| Check if there's already an open position in the same direction  |
//| Only counts positions opened by THIS EA (magic=123456)            |
//+------------------------------------------------------------------+
bool HasOpenPosition(string direction)
{
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong ticket = PositionGetTicket(i);
      if(ticket > 0)
      {
         // Check symbol match
         if(PositionGetString(POSITION_SYMBOL) == g_Symbol_Current)
         {
            // Check magic number to ensure it's from THIS EA only
            ulong magic = PositionGetInteger(POSITION_MAGIC);
            if(magic != 123456)
            {
               if(g_Debug)
                  Print("[INFO] Ignoring position ticket ", ticket, " - different EA (magic: ", magic, ")");
               continue;  // Skip positions from other EAs
            }
            
            // Check comment to ensure it's from THIS EA
            string comment = PositionGetString(POSITION_COMMENT);
            if(StringFind(comment, "Hybrid EA Trade") < 0)
            {
               if(g_Debug)
                  Print("[INFO] Ignoring position ticket ", ticket, " - manual trade (comment: '", comment, "')");
               continue;  // Skip manual trades
            }
            
            // Now check direction
            ENUM_POSITION_TYPE posType = (ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
            if(direction == "BUY" && posType == POSITION_TYPE_BUY)
            {
               if(g_Debug)
                  Print("[FOUND] Open BUY position. Ticket: ", ticket, " Comment: ", comment);
               return true;
            }
            if(direction == "SELL" && posType == POSITION_TYPE_SELL)
            {
               if(g_Debug)
                  Print("[FOUND] Open SELL position. Ticket: ", ticket, " Comment: ", comment);
               return true;
            }
         }
      }
   }
   return false;
}

//+------------------------------------------------------------------+
//| Open Trade Order with AI-calculated or manual SL/TP              |
//+------------------------------------------------------------------+
void OpenTrade(ENUM_ORDER_TYPE orderType, double aiSL = 0, double aiTP = 0)
{
   MqlTradeRequest request = {};
   MqlTradeResult result = {};
   
   request.action = TRADE_ACTION_DEAL;
   request.symbol = g_Symbol_Current;
   request.volume = g_LotSize;
   request.type = orderType;
   request.magic = 123456;
   request.comment = "Hybrid EA Trade";
   request.type_filling = ORDER_FILLING_IOC;  // Use IOC filling mode for gold
   
   if(orderType == ORDER_TYPE_BUY)
   {
      request.price = g_Ask;
      // Use AI-calculated SL/TP if available, otherwise use manual pips
      if(g_UseAISLTP && aiSL > 0 && aiTP > 0)
      {
         request.sl = aiSL;
         request.tp = aiTP;
      }
      else
      {
         request.sl = g_Ask - g_ManualStopLoss * g_Point;
         request.tp = g_Ask + g_ManualTakeProfit * g_Point;
      }
   }
   else
   {
      request.price = g_Bid;
      // Use AI-calculated SL/TP if available, otherwise use manual pips
      if(g_UseAISLTP && aiSL > 0 && aiTP > 0)
      {
         request.sl = aiSL;
         request.tp = aiTP;
      }
      else
      {
         request.sl = g_Bid + g_ManualStopLoss * g_Point;
         request.tp = g_Bid - g_ManualTakeProfit * g_Point;
      }
   }
   
   // Debug output
   Print("[DEBUG] Trade Request:");
   Print("  Symbol: ", request.symbol);
   Print("  Type: ", (orderType == ORDER_TYPE_BUY ? "BUY" : "SELL"));
   Print("  Volume: ", request.volume);
   Print("  Price: ", request.price);
   Print("  SL: ", request.sl);
   Print("  TP: ", request.tp);
   Print("  Using: ", (g_UseAISLTP && aiSL > 0 ? "AI-calculated" : "Manual"), " SL/TP");
   
   if(!OrderSend(request, result))
   {
      Print("[ERROR] Trade execution failed. Error: ", GetLastError());
      Print("[ERROR] Retcode: ", result.retcode);
      Print("[ERROR] Comment: ", result.comment);
   }
   else
   {
      // Log successful trade with details for win rate analysis
      string tradeLog = StringFormat(
         "[TRADE] TICKET:%d | TYPE:%s | PRICE:%.2f | SL:%.2f | TP:%.2f | TIME:%s",
         result.order,
         (orderType == ORDER_TYPE_BUY ? "BUY" : "SELL"),
         (orderType == ORDER_TYPE_BUY ? g_Ask : g_Bid),
         request.sl,
         request.tp,
         TimeToString(TimeCurrent(), TIME_DATE|TIME_MINUTES)
      );
      
      Print(tradeLog);
      
      // Write to file for later analysis
      int file_handle = FileOpen("trade_log.csv", FILE_READ|FILE_WRITE|FILE_CSV);
      if(file_handle != INVALID_HANDLE)
      {
         FileSeek(file_handle, 0, SEEK_END);
         FileWrite(file_handle, 
            IntegerToString(result.order),
            g_Symbol_Current,
            TimeToString(TimeCurrent(), TIME_DATE),
            (orderType == ORDER_TYPE_BUY ? "BUY" : "SELL"),
            DoubleToString((orderType == ORDER_TYPE_BUY ? g_Ask : g_Bid), _Digits),
            DoubleToString(request.sl, _Digits),
            DoubleToString(request.tp, _Digits),
            DoubleToString(request.tp - (orderType == ORDER_TYPE_BUY ? g_Ask : g_Bid), 1),
            "OPEN"
         );
         FileClose(file_handle);
         if(g_Debug)
            Print("[LOG] Trade written to trade_log.csv");
      }
   }
}

//+------------------------------------------------------------------+
//| Helper: Extract JSON Value                                       |
//+------------------------------------------------------------------+
string ExtractJSONValue(string json, string key)
{
   // Try to find with space: "key": "value"
   string searchKey = "\"" + key + "\": \"";
   int pos = StringFind(json, searchKey);
   
   if(pos < 0)
   {
      // Try without space: "key":"value"
      searchKey = "\"" + key + "\":\"";
      pos = StringFind(json, searchKey);
      if(pos < 0) 
      {
         // Try numeric value with space: "key": number
         searchKey = "\"" + key + "\": ";
         pos = StringFind(json, searchKey);
         if(pos >= 0)
         {
            pos += StringLen(searchKey);
            int endPos = StringFind(json, ",", pos);
            if(endPos < 0) endPos = StringFind(json, "}", pos);
            
            string result = StringSubstr(json, pos, endPos - pos);
            StringTrimLeft(result);
            StringTrimRight(result);
            return result;
         }
         
         // Try numeric value WITHOUT space: "key":number
         searchKey = "\"" + key + "\":";
         pos = StringFind(json, searchKey);
         if(pos < 0) return "";
         
         pos += StringLen(searchKey);
         int endPos = StringFind(json, ",", pos);
         if(endPos < 0) endPos = StringFind(json, "}", pos);
         
         string result = StringSubstr(json, pos, endPos - pos);
         StringTrimLeft(result);
         StringTrimRight(result);
         return result;
      }
      
      pos += StringLen(searchKey);
      int endPos = StringFind(json, "\"", pos);
      return StringSubstr(json, pos, endPos - pos);
   }
   else
   {
      pos += StringLen(searchKey);
      int endPos = StringFind(json, "\"", pos);
      return StringSubstr(json, pos, endPos - pos);
   }
}

//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   if(g_Debug)
      Print("[DEINIT] EA stopped. Reason: ", reason);
}
