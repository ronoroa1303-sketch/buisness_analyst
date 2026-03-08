import pandas as pd
from typing import Optional, Dict, Any
from statsmodels.tsa.arima.model import ARIMA
from pydantic import BaseModel
from utils.logger import logger
import warnings
warnings.filterwarnings("ignore") # Ignore statsmodels convergence warnings

class ForecastResult(BaseModel):
    dates: list[str]
    values: list[float]
    confidence_lower: list[float]
    confidence_upper: list[float]

def forecast_with_arima(df: pd.DataFrame, 
                       date_column: str, 
                       value_column: str, 
                       periods: int = 12,
                       order: tuple = (1, 1, 1)) -> Optional[ForecastResult]:
    """
    Applies an ARIMA model to a timeseries DataFrame to forecast future values.
    
    Args:
        df: The historical data
        date_column: Name of the column with dates
        value_column: Name of the metric column to forecast
        periods: Number of steps ahead to forecast
        order: ARIMA (p,d,q) order
    """
    try:
        # Preprocessing Data
        df = df.copy()
        df[date_column] = pd.to_datetime(df[date_column])
        df = df.sort_values(by=date_column)
        df.set_index(date_column, inplace=True)
        
        # Ensure daily/monthly freq if possible
        if df.index.inferred_freq:
            df = df.asfreq(df.index.inferred_freq)
        else:
            # Fallback resample to daily if messy
            df = df.resample('D').sum()
            
        series = df[value_column].fillna(0)
        
        # Fit Model
        logger.info(f"Fitting ARIMA{order} model for {periods} periods.")
        model = ARIMA(series, order=order)
        fitted_model = model.fit()
        
        # Predict
        forecast = fitted_model.get_forecast(steps=periods)
        predicted_mean = forecast.predicted_mean
        conf_int = forecast.conf_int()
        
        return ForecastResult(
            dates=[d.strftime('%Y-%m-%d') for d in predicted_mean.index],
            values=predicted_mean.tolist(),
            confidence_lower=conf_int.iloc[:, 0].tolist(),
            confidence_upper=conf_int.iloc[:, 1].tolist()
        )
        
    except Exception as e:
        logger.error(f"ARIMA Forecasting failed: {e}")
        return None
