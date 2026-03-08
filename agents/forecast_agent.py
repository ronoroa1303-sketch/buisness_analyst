import pandas as pd
from typing import Dict, Any
from forecasting.arima_model import forecast_with_arima
from forecasting.prophet_model import forecast_with_prophet
from utils.logger import logger

class ForecastAgent:
    def __init__(self):
        pass

    def run(self, data: list[dict], model_type: str = "arima", periods: int = 12) -> Dict[str, Any]:
        """
        Receives tabular data (from DataAgent) and applies forecasting.
        Assumes data has at least a date-like column and a numeric column.
        """
        if not data:
            return {"status": "error", "message": "No historical data provided for forecasting."}
            
        try:
            df = pd.DataFrame(data)
            
            # Heuristic: Find the date column and the metric column
            date_col = next((c for c in df.columns if 'date' in c.lower() or 'time' in c.lower() or df[c].dtype == 'datetime64[ns]'), None)
            
            if not date_col and len(df.columns) >= 2:
                # Guess the first object/string column is date
                date_col = df.select_dtypes(include=['object', 'string']).columns[0]
                
            num_cols = df.select_dtypes(include=['number']).columns.tolist()
            if not num_cols:
                return {"status": "error", "message": "No numeric data found to forecast."}
                
            val_col = num_cols[0] # Pick the first numeric column
            
            logger.info(f"Targeting columns {date_col} and {val_col} for forecasting.")
            
            if model_type == "prophet":
                result = forecast_with_prophet(df, date_col, val_col, periods)
            else:
                result = forecast_with_arima(df, date_col, val_col, periods)
                
            if result:
                return {
                    "status": "success",
                    "forecast_dates": result.dates,
                    "forecast_values": result.values,
                    "confidence_lower": result.confidence_lower,
                    "confidence_upper": result.confidence_upper,
                    "target_metric": val_col
                }
            else:
                return {"status": "error", "message": "Forecasting model failed to converge."}
                
        except Exception as e:
            logger.error(f"Forecast Agent failure: {e}")
            return {"status": "error", "message": str(e)}
