# 📈 Stock Market Trend Prediction App

Welcome to the **Stock Market Trend Prediction App**, a web-based interactive tool built with [Streamlit](https://streamlit.io) that allows users to visualize and compare historical stock prices and predict future stock trends using a trained LSTM model.

---

## 🚀 Features

- 🔍 **Compare Two Stocks** side by side by entering ticker symbols (e.g., `AAPL`, `MSFT`, `GOOGL`)
- 📊 **Interactive Visualizations**: Compare raw closing prices and normalized price charts
- 🤖 **LSTM-Based Price Prediction**: Predicts future trends from historical stock data for both selected stocks
- 🧠 **Pre-trained Keras Model** included for fast inference
- ⚡ **Streamlit Web App**: Clean, responsive, and easy to use interface
- 💡 **User Interractivity**: Given a dropdown of several stock tickers for absolute newcomers in stock market world

---

## 🧠 Model Overview

The model is a Long Short-Term Memory (LSTM) neural network trained on stock closing prices to capture time-based dependencies and predict future trends.

- Model type: LSTM (Keras)
- Input: Last 100 days of stock closing prices
- Output: Next-day stock price prediction
- Training data range: `2012-01-01` to `previous date`

---

## 📁 Project Structure

stock-trend-app/ <br>├── app.py        # Main Streamlit application <br>├── keras_model.keras        # Pre-trained LSTM model <br>├── requirements.txt        # Dependency file <br>└── README.md        # Project documentation


---

## 📦 Installation

1. **Clone the Repository**
   ```bash
   git clone https://github.com/your-username/stock-trend-app.git
   cd stock-trend-app

---

## ▶️ Run the App
   ```bash
   streamlit run app.py
   Then open the provided local URL in your browser to access the app.
  ```
---

## 🧪 Example Tickers to Try
    AAPL → Apple Inc.
    MSFT → Microsoft Corp. (default)
    TSLA → Tesla Inc.
    GOOGL → Google Inc.
    SBIN.NS → State Bank of India (NSE India)

---

## 📌 Notes
 - app fetches data from Yahoo Finance via the yfinance package.
 - Predictions are visualized alongside actual prices to compare model performance.
 - The model is trained offline and loaded in real-time during app use.
 - Charts include:
      - Closing price comparison
      - Normalized growth from a common starting point
      - Actual vs predicted future prices for each selected stock

---

## 📤 Deployment
   Link: https://stock-market-trend-prediction-srinjoy.streamlit.app/

---

## 🧑‍💻 Author
 ### Srinjoy Ganguly
 🔗 LinkedIn (www.linkedin.com/in/srinjoyganguly0711) <br>
📧 Mail Id (srinjoyganguly2003@gmail.com)

---

## 📜 License
 This project is licensed under the MIT License — feel free to use and modify! Happy for creative collaborations as well.

---

## 📽️Working Demo
   Link: https://photos.app.goo.gl/ZrBZmh4Bvmbw87qz7
   ```
   - Initial video is about the Version 1(Only predict the stock price for certain stock)
   - Second video contains working of Version 2(Simultaneous prediction and comparison of two stock prices)
   ```
