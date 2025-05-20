#HAVE SOME PATIENCE FOR STREAMLIT TO WORK!!!!
#SOME DEFAULT stocks--> SBIN.NS--> SBI, AAPL--> Apple


#import yfinance as yf  
#import numpy as np
#import pandas as pd
#import matplotlib.pyplot as plt
#import pandas_datareader as data #used to read data
#import streamlit as st  #our web support-python

#from tensorflow.python.keras.models import load_model
#from tensorflow.keras.models import load_model98 
import yfinance as yf
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from tensorflow.keras.models import load_model
from sklearn.preprocessing import MinMaxScaler
import time

# ------------------------ Helper Function ------------------------

# Retry download until valid data is fetched or give up
#max_retries = 5
#for attempt in range(max_retries):
#    data = yf.download(user_input, start='2012-01-01', end='2019-12-31')
#    
    # Check if download succeeded AND data has the required 'Close' column
#    if not data.empty and 'Close' in data.columns and data['Close'].dropna().shape[0] > 100:
#        break
#    else:
#        st.warning(f"⚠️ Data fetch failed on attempt {attempt+1}. Retrying in 5 seconds...")
#        time.sleep(5)
#else:
#    st.error("❌ Failed to fetch sufficient valid stock data after multiple attempts. You may be rate-limited by Yahoo Finance. Please try again later or change the ticker.")
#    st.stop()



# ------------------------ Streamlit App ------------------------
st.title('Stock Trend Prediction')

user_input = st.text_input('Enter Stock Ticker', 'MSFT')  #by default setting to microsoft
#data = yf.download(user_input, start = '2012-01-01', end='2019-12-31')
data = yf.download(user_input, start='2012-01-01', end=today)

# Check if data is empty
if data.empty:
    st.error("No data fetched for this ticker. Try a different symbol or wait if you've been rate-limited.")
    st.stop()


#Describing data
st.subheader(f'Data from 2012 - {today.year}')  #####updated
st.write(data.describe())

#VISUALIZATIONS
st.subheader('Closing Price vs Time Chart')
fig = plt.figure(figsize=(12,6))
plt.plot(data.Close)
plt.xlabel('Time')
plt.ylabel('Closing Price')
st.pyplot(fig)


st.subheader('Closing Price vs Time Chart with 100MA')
ma100 = data.Close.rolling(100).mean()
fig = plt.figure(figsize=(12,6))
plt.plot(ma100, 'r')
plt.plot(data.Close, 'b')
plt.xlabel('Time')
plt.ylabel('Closing Price')
st.pyplot(fig)

st.subheader('Closing Price vs Time Chart with 100MA & 200MA')
ma100 = data.Close.rolling(100).mean()
ma200 = data.Close.rolling(200).mean()
fig = plt.figure(figsize=(12,6))
plt.plot(ma100, 'r')
plt.plot(ma200, 'g')
plt.plot(data.Close, 'b')
plt.xlabel('Time')
plt.ylabel('Closing Price')
st.pyplot(fig)



#SPLITING DATA INTO TRAINING AND TESTING
data_training = pd.DataFrame(data['Close'][0 : int(len(data)*0.70)])
data_testing = pd.DataFrame(data['Close'][int(len(data)*0.70) : int(len(data))]) 



#SCALING DATA(scale data from 0 to 1)
from sklearn.preprocessing import MinMaxScaler
scaler = MinMaxScaler(feature_range=(0,1))

#fitting the training dataset
data_training_array = scaler.fit_transform(data_training)



#Load my model
model = load_model('keras_model.keras')


#Testing part
past_100_days = data_training.tail(100)
final_df = pd.concat([past_100_days, data_testing], ignore_index=True)
input_data = scaler.fit_transform(final_df)

#st.write(model.summary())

x_test = []
y_test = []

for i in range(100, input_data.shape[0]) :
    x_test.append(input_data[i-100 : i])
    y_test.append(input_data[i , 0])
    
x_test, y_test = np.array(x_test), np.array(y_test)

print(model.summary())

#Making predictions
y_predicted = model.predict(x_test)
scaler = scaler.scale_


scale_factor = 1/scaler[0] #because scaler won't be same for every stock-->dynamic
y_predicted = y_predicted*scale_factor
y_test = y_test*scale_factor


#PLOTTING FIGURE--> final Graph
st.subheader('Predicted vs Original')
fig2 = plt.figure(figsize=(12,6))
plt.plot(y_test, 'b', label='Original Price')
plt.plot(y_predicted, 'r', label='Predicted Price')
plt.xlabel('Time')
plt.ylabel('Price')
plt.legend()
st.pyplot(fig2)
