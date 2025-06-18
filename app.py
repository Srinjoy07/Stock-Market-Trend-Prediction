###UPDATE--2--Dynamic input

import yfinance as yf
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
from tensorflow.keras.models import load_model
from sklearn.preprocessing import MinMaxScaler
import datetime

##updated
from fpdf import FPDF
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os

# ----------------- Page Title -----------------
st.title('📈 Stock Trend Comparison and Prediction')

# ----------------- Ticker Example Section -----------------
with st.expander("💡 Example Stock Tickers (Click to Expand)"):
    st.markdown("""
    Here are some example stock tickers you can try:
    
    | Company       | Ticker     |
    |---------------|------------|
    | Apple         | `AAPL`     |
    | Microsoft     | `MSFT`     |
    | Google        | `GOOGL`    |
    | Tesla         | `TSLA`     |
    | SBI (India)   | `SBIN.NS`  |
    | Infosys (India)| `INFY.NS` |
    | TCS(India)    |  `TCS.NS`  |
    
    ℹ️ You can use tickers from **NSE** or **NASDAQ**, as long as Yahoo Finance supports them.
    ℹ️ Keep in mind to use similar currency stocks(Ex: TCS.NS v/s INFY.NS or, AAPL v/s MSFT)
    """)

# ----------------- User Inputs in Columns -----------------
st.subheader("Enter Two Stock Tickers")

col1, col2 = st.columns(2)
with col1:
    stock1 = st.text_input('First Stock Ticker', 'AAPL').strip().upper()
with col2:
    stock2 = st.text_input('Second Stock Ticker', 'MSFT').strip().upper()


##################################################for EMAIL
email = st.text_input("📧 Enter your email to receive the stock summary report (PDF):")

tickers = [stock1, stock2]

# ----------------- Fetch Data -----------------
today = datetime.date.today()
stock_data = {}

for ticker in tickers:
    if ticker:
        data = yf.download(ticker, start='2012-01-01', end=today)
        if data.empty:
            st.warning(f"⚠️ No data for {ticker}. Try another.")
        else:
            stock_data[ticker] = data
            st.success(f"✅ Data successfully fetched for {ticker}")

if len(stock_data) < 2:
    st.error("❌ Need at least two valid tickers to proceed.")
    st.stop()

# ----------------- Basic Statistics -----------------
st.subheader(f"📊 Data Summary")
for ticker, data in stock_data.items():
    st.write(f"**{ticker}**: {data.index.min().date()} to {data.index.max().date()}")
    st.dataframe(data.describe())

# ----------------- Price Charts -----------------
st.subheader(f'📈 Closing Prices Over Time')
fig1 = plt.figure(figsize=(12, 6))
for ticker, data in stock_data.items():
    plt.plot(data['Close'], label=ticker)
plt.xlabel('Time')
plt.ylabel('Closing Price')
plt.legend()
st.pyplot(fig1)

# ----------------- Normalized Price Chart -----------------
# ----------------- Normalized Price Chart (Improved and Fixed) -----------------
st.subheader(f'📊 Normalized Price Comparison')
fig2 = plt.figure(figsize=(12, 6))

for ticker, data in stock_data.items():
    close_prices = data['Close'].dropna()

    if close_prices.empty:
        st.warning(f"⚠️ Skipping {ticker}: No valid closing price data.")
        continue

    try:
        first_value = float(close_prices.iloc[0])
        if np.isnan(first_value) or first_value == 0:
            st.warning(f"⚠️ Skipping {ticker}: Invalid or zero first closing price.")
            continue

        normalized = close_prices / first_value
        plt.plot(close_prices.index, normalized, label=ticker)
    except Exception as e:
        st.warning(f"⚠️ Could not normalize {ticker}: {e}")

plt.xlabel('Time')
plt.ylabel('Normalized Price')
plt.legend()
st.pyplot(fig2)




#st.subheader(f'📊 Normalized Price Comparison')
#fig2 = plt.figure(figsize=(12, 6))
#for ticker, data in stock_data.items():
#    norm = data['Close'] / data['Close'].iloc[0]
#    plt.plot(norm, label=ticker)
#plt.xlabel('Time')
#plt.ylabel('Normalized Price')
#plt.legend()
#st.pyplot(fig2)

# ----------------- Load Model -----------------
try:
    model = load_model('keras_model.keras')
except:
    st.error("❌ keras_model.keras not found!")
    st.stop()

# ----------------- Helper: Predict Function -----------------
def predict_stock(data, model):
    data_close = pd.DataFrame(data['Close'])
    
    train_len = int(len(data_close) * 0.70)
    data_train = data_close[:train_len]
    data_test = data_close[train_len:]
    
    scaler = MinMaxScaler(feature_range=(0,1))
    data_train_scaled = scaler.fit_transform(data_train)
    
    past_100 = data_train.tail(100)
    final_df = pd.concat([past_100, data_test], ignore_index=True)
    input_data = scaler.transform(final_df)
    
    x_test, y_test = [], []
    for i in range(100, input_data.shape[0]):
        x_test.append(input_data[i-100:i])
        y_test.append(input_data[i, 0])
    
    x_test, y_test = np.array(x_test), np.array(y_test)
    
    y_predicted = model.predict(x_test)
    
    scale_factor = 1 / scaler.scale_[0]
    y_predicted = y_predicted * scale_factor
    y_test = y_test * scale_factor
    
    return y_test, y_predicted

# ----------------- Predict & Plot for Each Stock -----------------
def plot_predictions(y_test, y_predicted, stock_name):
    st.subheader(f'📉 Predicted vs Actual for {stock_name}')
    fig = plt.figure(figsize=(12, 6))
    plt.plot(y_test, label='Actual Price')
    plt.plot(y_predicted, label='Predicted Price')
    plt.xlabel('Time')
    plt.ylabel('Price')
    plt.legend()
    st.pyplot(fig)

for ticker in stock_data.keys():
    try:
        y_test, y_pred = predict_stock(stock_data[ticker], model)
        plot_predictions(y_test, y_pred, ticker)
    except Exception as e:
        st.error(f"Prediction failed for {ticker}: {e}")


##############################################################################################################
# ----------------- Generate PDF Report -----------------
def generate_pdf_report(ticker, data):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Stock Summary Report for {ticker}", ln=True, align='C')
    pdf.ln(10)

    desc = data.describe()
    for col in desc.columns:
        pdf.cell(200, 10, txt=f"{col}:", ln=True)
        for idx in desc.index:
            pdf.cell(200, 10, txt=f"  {idx}: {desc[col][idx]:.2f}", ln=True)
        pdf.ln(5)

    path = f"{ticker}_report.pdf"
    pdf.output(path)
    return path

# ----------------- Email Report Function -----------------
def send_email_with_attachment(receiver_email, subject, body, attachment_path):
    sender_email = "srinjoyganguly1103@gmail.com"
    sender_password = "Srinjoy2003@"

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject
    message.attach(MIMEText(body, "plain"))

    with open(attachment_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f"attachment; filename= {os.path.basename(attachment_path)}")
        message.attach(part)

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, message.as_string())

# ----------------- Generate & Send Report -----------------
for ticker in stock_data:
    data = stock_data[ticker]
    report_path = generate_pdf_report(ticker, data)

    if st.button(f"📤 Email Report for {ticker}"):
        if email:
            try:
                send_email_with_attachment(
                    email,
                    f"Stock Report: {ticker}",
                    f"Attached is the stock summary report for {ticker}.",
                    report_path
                )
                st.success(f"✅ Report for {ticker} sent to {email}")
            except Exception as e:
                st.error(f"❌ Failed to send email: {e}")
        else:
            st.warning("⚠️ Please enter a valid email address above.")





###############################################################################################################################################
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
#import yfinance as yf
#import numpy as np
#import pandas as pd
#import matplotlib.pyplot as plt
#import streamlit as st
#from tensorflow.keras.models import load_model
#from sklearn.preprocessing import MinMaxScaler
#import time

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
#st.title('Stock Trend Prediction')

#user_input = st.text_input('Enter Stock Ticker', 'MSFT')  #by default setting to microsoft
#data = yf.download(user_input, start = '2012-01-01', end='2019-12-31')
#data = yf.download(user_input, start='2012-01-01', end='2024-12-31')

# Check if data is empty
#if data.empty:
#    st.error("No data fetched for this ticker. Try a different symbol or wait if you've been rate-limited.")
#    st.stop()


#Describing data
#st.subheader('Data from 2012 - 2024')  #####updated
#st.write(data.describe())

#VISUALIZATIONS
#st.subheader('Closing Price vs Time Chart')
#fig = plt.figure(figsize=(12,6))
#plt.plot(data.Close)
#plt.xlabel('Time')
#plt.ylabel('Closing Price')
#st.pyplot(fig)


#st.subheader('Closing Price vs Time Chart with 100MA')
#ma100 = data.Close.rolling(100).mean()
#fig = plt.figure(figsize=(12,6))
#plt.plot(ma100, 'r')
#plt.plot(data.Close, 'b')
#plt.xlabel('Time')
#plt.ylabel('Closing Price')
#st.pyplot(fig)

#st.subheader('Closing Price vs Time Chart with 100MA & 200MA')
#ma100 = data.Close.rolling(100).mean()
#ma200 = data.Close.rolling(200).mean()
#fig = plt.figure(figsize=(12,6))
#plt.plot(ma100, 'r')
#plt.plot(ma200, 'g')
#plt.plot(data.Close, 'b')
#plt.xlabel('Time')
#plt.ylabel('Closing Price')
#st.pyplot(fig)



#SPLITING DATA INTO TRAINING AND TESTING
#data_training = pd.DataFrame(data['Close'][0 : int(len(data)*0.70)])
#data_testing = pd.DataFrame(data['Close'][int(len(data)*0.70) : int(len(data))]) 



#SCALING DATA(scale data from 0 to 1)
#from sklearn.preprocessing import MinMaxScaler
#scaler = MinMaxScaler(feature_range=(0,1))

#fitting the training dataset
#data_training_array = scaler.fit_transform(data_training)



#Load my model
#model = load_model('keras_model.keras')


#Testing part
#past_100_days = data_training.tail(100)
#final_df = pd.concat([past_100_days, data_testing], ignore_index=True)
#input_data = scaler.fit_transform(final_df)

#st.write(model.summary())

#x_test = []
#y_test = []

#for i in range(100, input_data.shape[0]) :
#    x_test.append(input_data[i-100 : i])
#    y_test.append(input_data[i , 0])
    
#x_test, y_test = np.array(x_test), np.array(y_test)

#print(model.summary())

#Making predictions
#y_predicted = model.predict(x_test)
#scaler = scaler.scale_


#scale_factor = 1/scaler[0] #because scaler won't be same for every stock-->dynamic
#y_predicted = y_predicted*scale_factor
#y_test = y_test*scale_factor


#PLOTTING FIGURE--> final Graph
#st.subheader('Predicted vs Original')
#fig2 = plt.figure(figsize=(12,6))
#plt.plot(y_test, 'b', label='Original Price')
#plt.plot(y_predicted, 'r', label='Predicted Price')
#plt.xlabel('Time')
#plt.ylabel('Price')
#plt.legend()
#st.pyplot(fig2)

###############################UPDATED--1########################################################################################################################

#import yfinance as yf
#import numpy as np
#import pandas as pd
#import matplotlib.pyplot as plt
#import streamlit as st
#from tensorflow.keras.models import load_model
#from sklearn.preprocessing import MinMaxScaler
#import datetime

# ----------------- Page Title -----------------
#st.title('📈 Stock Trend Comparison and Prediction')

# ----------------- User Inputs -----------------
#col1, col2 = st.columns(2)
#with col1:
#    stock1 = st.text_input('Enter First Stock Ticker', 'AAPL')
#with col2:
#    stock2 = st.text_input('Enter Second Stock Ticker', 'MSFT')

# ----------------- Fetch Data -----------------
#today = datetime.date.today()

#data1 = yf.download(stock1, start='2012-01-01', end=today)
#data2 = yf.download(stock2, start='2012-01-01', end=today)

#if data1.empty or data2.empty:
#    st.error("❌ One or both tickers returned no data.")
#    st.stop()

#st.success("✅ Data successfully fetched!")

# ----------------- Basic Statistics -----------------
#st.subheader(f"Data Summary")
#st.write(f"**{stock1}**: {data1.index.min().date()} to {data1.index.max().date()}")
#st.write(data1.describe())

#st.write(f"**{stock2}**: {data2.index.min().date()} to {data2.index.max().date()}")
#st.write(data2.describe())

# ----------------- Price Charts -----------------
#st.subheader(f'Closing Prices Over Time')
#fig1 = plt.figure(figsize=(12,6))
#plt.plot(data1['Close'], label=stock1)
#plt.plot(data2['Close'], label=stock2)
#plt.xlabel('Time')
#plt.ylabel('Closing Price')
#plt.legend()
#st.pyplot(fig1)

# ----------------- Normalized Price Chart -----------------
#st.subheader(f'Normalized Price Comparison')
#norm1 = data1['Close'] / data1['Close'].iloc[0]
#norm2 = data2['Close'] / data2['Close'].iloc[0]
#fig2 = plt.figure(figsize=(12,6))
#plt.plot(norm1, label=stock1)
#plt.plot(norm2, label=stock2)
#plt.xlabel('Time')
#plt.ylabel('Normalized Price')
#plt.legend()
#st.pyplot(fig2)
#st.subheader(f'Normalized Price Comparison')
#norm1 = data1['Close'] / data1['Close'].iloc[0]
#norm2 = data2['Close'] / data2['Close'].iloc[0]
#fig2 = plt.figure(figsize=(12,6))
#plt.plot(norm1, label=stock1)
#plt.plot(norm2, label=stock2)
#plt.xlabel('Time')
#plt.ylabel('Normalized Price')
#plt.legend()
#st.pyplot(fig2)



# ----------------- Load Model -----------------
#model = load_model('keras_model.keras')

# ----------------- Helper: Predict Function -----------------
#def predict_stock(data, model):
#    data_close = pd.DataFrame(data['Close'])

    # Train-test split
#    train_len = int(len(data_close) * 0.70)
#    data_train = data_close[:train_len]
#    data_test = data_close[train_len:]

    # Scale
#    scaler = MinMaxScaler(feature_range=(0,1))
#   data_train_scaled = scaler.fit_transform(data_train)

    # Prepare input for testing
#    past_100 = data_train.tail(100)
#    final_df = pd.concat([past_100, data_test], ignore_index=True)
#    input_data = scaler.transform(final_df)

#    x_test = []
#    y_test = []

#    for i in range(100, input_data.shape[0]):
#        x_test.append(input_data[i-100:i])
#        y_test.append(input_data[i, 0])

#    x_test, y_test = np.array(x_test), np.array(y_test)

    # Predict
#    y_predicted = model.predict(x_test)

    # Rescale
#    scale_factor = 1 / scaler.scale_[0]
#    y_predicted = y_predicted * scale_factor
#    y_test = y_test * scale_factor

#    return y_test, y_predicted

# ----------------- Predict & Plot for Each Stock -----------------
#def plot_predictions(y_test, y_predicted, stock_name):
#    st.subheader(f'📉 Predicted vs Actual for {stock_name}')
#    fig = plt.figure(figsize=(12,6))
#    plt.plot(y_test, label='Actual Price')
#    plt.plot(y_predicted, label='Predicted Price')
#    plt.xlabel('Time')
#    plt.ylabel('Price')
#    plt.legend()
#    st.pyplot(fig)

#y_test_1, y_pred_1 = predict_stock(data1, model)
#plot_predictions(y_test_1, y_pred_1, stock1)

#y_test_2, y_pred_2 = predict_stock(data2, model)
#plot_predictions(y_test_2, y_pred_2, stock2)
