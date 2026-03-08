import pandas as pd
from typing import Optional
from prophet import Prophet
from utils.logger import logger
from forecasting.arima_model import ForecastResult
import logging

# Suppress cmdstanpy logging
logging.getLogger("cmdstanpy").setLevel(logging.ERROR)

def forecast_with_prophet(df: pd.DataFrame, 
                         date_column: str, 
                         value_column: str, 
                         periods: int = 12,
                         freq: str = 'D') -> Optional[ForecastResult]:
    """
    Applies Facebook Prophet to a timeseries DataFrame.
    """
    try:
        # Preprocessing Data for Prophet (requires 'ds' and 'y' columns)
        p_df = pd.DataFrame({
            'ds': pd.to_datetime(df[date_column]),
            'y': df[value_column]
        })
        
        logger.info(f"Fitting Prophet model for {periods} periods.")
        # Fit Model
        model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False
        )
        model.fit(p_df)
        
        # Predict
        future = model.make_future_dataframe(periods=periods, freq=freq)
        forecast = model.predict(future)
        
        # Extract only the predicted tail
        predictions = forecast.tail(periods)
        
        return ForecastResult(
            dates=[d.strftime('%Y-%m-%d') for d in predictions['ds']],
            values=predictions['yhat'].tolist(),
            confidence_lower=predictions['yhat_lower'].tolist(),
            confidence_upper=predictions['yhat_upper'].tolist()
        )
        
    except Exception as e:
        logger.error(f"Prophet Forecasting failed: {e}")
        return None
