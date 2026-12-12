
# 💰 Personal Finance Dashboard

A web-based Personal Finance Dashboard built using Python and Streamlit. This application helps users manage their income and expenses, track monthly budgets, monitor savings, and understand their financial activities through interactive charts and reports.

## 📌 Features

- **Dashboard Overview:** View total income, expenses, and balance.
- **Transaction Management:** Add, edit, delete, search, and filter transactions.
- **Category Selection:** Choose different categories for income and expenses.
- **Budget Tracker:** Set monthly budgets for expense categories and monitor actual spending.
- **Budget Management:** Edit and delete saved budgets.
- **Savings Goal Tracker:** Set a savings goal and monitor your progress.
- **Interactive Charts:** Visualize monthly income, expenses, savings trends, and expense categories.
- **Financial Reports:** View monthly financial summaries, including income, expenses, and net savings.
- **CSV Export:** Download transaction records and monthly financial reports.

## 🛠️ Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- Plotly

## 📂 Project Structure

finance-dashboard/
│
├── app.py
├── database.py
├── requirements.txt
├── README.md
└── .gitignore

*Note: The SQLite database is created locally when the application runs, if it does not already exist.*

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Alisha0928/personal-finance-dashboard.git
```

### 2. Navigate to the project folder

```bash
cd personal-finance-dashboard
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

For Windows:

```bash
.venv\Scripts\activate
```

### 5. Install the required libraries

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

The dashboard will open in your web browser.

## 🎯 Project Objective

The main objective of this project is to develop a simple and user-friendly financial management application that helps users record transactions, control expenses, plan monthly budgets, and track savings. It also demonstrates the practical use of Python, database management, data analysis, and interactive data visualization.

## 👩‍💻 Developer

**Developed as a Python portfolio project.**

## 📸 Project Screenshots

### 1. Dashboard Overview
![Dashboard Overview](screenshots/Dashboard1.png)

### 2. Dashboard Analytics
![Dashboard Analytics](screenshots/Dashboard2.png)

![Dashboard Charts](screenshots/Dashboard3.png)

### 3. Transaction Management
![Transaction Management](screenshots/Transaction1.png)

![Transaction Management](screenshots/Transaction2.png)

### 4. Budget Tracker
![Budget Tracker](screenshots/Budget_tracker.png)

### 5. Financial Reports
![Financial Reports](screenshots/Financial_report.png)

### 6. Data Backup
![Data Backup](screenshots/Data_backup.png)