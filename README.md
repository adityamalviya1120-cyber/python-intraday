# 📈 Python Intraday Trading – Auto Stock Suggestion Tool

A lightweight Python-based intraday trading helper that gives **real-time stock suggestions** based on market data.  
It can check live price feeds, apply filters, and notify which stocks might be good for intraday trading under a limited budget.

---

## 🚀 Features

- 🔹 Fetch live market data using NSE APIs (or broker WebSocket feeds)
- 🔹 Filters stocks based on:
  - Price range (₹0 – ₹1500 or configurable)
  - Volume spike
  - Breakout / support condition
  - Percentage change & volatility
- 🔹 Gives **BUY suggestions** in console or API output
- 🔹 Can be integrated with:
  - Shoonya (Finvasia) API
  - Zerodha KiteTicker
  - Web UI or Mobile App (future plan)
- 🔹 Optional – Export logs & results using CSV / Pandas

---

## 🧱 Folder Structure
python-intraday/
│── main.py # Core program – real-time filtering
│── stocks.json # List of stocks to scan
│── results/ # Suggestions output (CSV / logs)
│── requirements.txt # Python dependencies
└── README.md # Documentation


---

## 🛠️ Installation & Setup

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/adityamalviya1120-cyber/python-intraday.git
cd python-intraday

### 2️⃣**Install Dependencies**
pip install -r requirements.txt

▶️ Usage
Run Script – Terminal

