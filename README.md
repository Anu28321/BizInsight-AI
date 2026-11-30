# 🧠 BizInsight AI – AI-Powered Business Intelligence Platform

An intelligent Business Intelligence (BI) platform that transforms raw business data into meaningful insights using data analytics, machine learning, interactive visualizations, and Generative AI.

**Live Demo:** [Open BizInsight AI](https://anu28321-bizinsight-ai-app-xrohlm.streamlit.app/)

**GitHub Repository:** [BizInsight AI](https://github.com/Anu28321/BizInsight-AI)

---

## 📌 Project Overview

BizInsight AI is a web-based Business Intelligence platform designed to help businesses understand their performance and make data-driven decisions.

The platform analyzes business datasets, tracks important performance indicators, identifies unusual patterns, forecasts future trends, and generates AI-powered business recommendations.

By combining Python, Machine Learning, interactive dashboards, and Google's Gemini AI, BizInsight AI makes business data analysis easier and more accessible.

## 🎯 Project Objectives

- Transform raw business data into actionable insights.
- Monitor business performance through interactive dashboards.
- Analyze sales, revenue, and profitability.
- Forecast future business trends using Machine Learning.
- Identify unusual patterns in business data.
- Generate intelligent recommendations using Gemini AI.
- Support data-driven business decision-making.

## ✨ Key Features

### 1. 📊 Interactive Business Dashboard
- Total revenue and profit tracking.
- Order and customer statistics.
- Product-wise sales analysis.
- Category-wise performance visualization.
- Key Performance Indicator (KPI) monitoring.

### 2. 📈 Sales Analytics
- Monthly sales and profit analysis.
- Product performance comparison.
- Category-wise revenue analysis.
- Interactive charts and visualizations.

### 3. 🤖 Machine Learning & Forecasting
- Sales forecasting using Linear Regression.
- Random Forest-based prediction.
- Customer segmentation using K-Means clustering.
- Customer churn risk estimation.
- Anomaly detection using Isolation Forest.

### 4. 🧠 Gemini AI Business Intelligence Assistant
- Ask questions about business data using natural language.
- Generate AI-powered business insights.
- Identify important business trends.
- Receive actionable business recommendations.
- Analyze revenue and profitability.

### 5. 🔍 Data Management & Analysis
- Upload CSV and Excel datasets.
- Preview uploaded business data.
- Detect missing values and duplicate records.
- Perform basic data cleaning.
- Explore datasets using SQL queries with DuckDB.

### 6. 📉 Data Visualization
- Bar charts.
- Line charts.
- Pie charts.
- Scatter plots.
- Histograms.

### 7. 📑 Reports & Export
- Export business data as CSV.
- Generate Excel reports.
- Download PDF business reports.
- Export analytical summaries.

### 8. 🔐 User Role Management
- Admin access.
- Analyst access.
- Viewer access.
- Role-based page navigation.

*Note: The current authentication implementation is intended for demonstration, not production-grade security.*

### 9. 📌 Additional Features
- Data quality monitoring.
- Customer analytics.
- Smart business recommendations.
- Natural language data queries.
- KPI target tracking.
- System activity monitoring.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / UI | Streamlit |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Data Visualization | Plotly |
| Database / SQL Analytics | DuckDB |
| Generative AI | Google Gemini API |
| PDF Generation | ReportLab |
| Development Tools | VS Code, Git, GitHub |
| Deployment | Streamlit Community Cloud |

## 🏗️ Project Architecture

```text
                 Business Data
                       |
                       v
              Data Upload & Processing
                       |
                       v
                Data Cleaning
                       |
                       v
              Business Data Analysis
                       |
          +------------+------------+
          |            |            |
          v            v            v
      Analytics    Machine       SQL Explorer
      Dashboard    Learning
          |            |            |
          +------------+------------+
                       |
                       v
                 Gemini AI
                       |
                       v
             Business Intelligence
                  Insights
                       |
                       v
             Reports & Recommendations
```

## 📂 Project Structure

```text
BizInsight-AI/
│
├── app.py
│
├── pages/
│   ├── dashboard.py
│   ├── sales_analytics.py
│   ├── forecasting.py
│   ├── ai_insights.py
│   ├── sql_explorer.py
│   ├── export_centre.py
│   ├── pdf_report.py
│   ├── data_upload.py
│   ├── data_visualization.py
│   ├── data_quality.py
│   ├── customer_analytics.py
│   ├── anomaly_detection.py
│   ├── recommendations.py
│   ├── natural_language_query.py
│   ├── ai_chat_assistant.py
│   ├── system_monitoring.py
│   ├── user_authentication.py
│   ├── kpi_tracker.py
│   └── smart_recommendations.py
│
├── assets/
│   └── style.css
│
├── data/
│   └── sales_data.csv
│
├── .streamlit/
│   └── secrets.toml
│
├── requirements.txt
├── .gitignore
└── README.md
```

*The `.streamlit/secrets.toml` file is a local configuration file and should not be committed to GitHub.*

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- Visual Studio Code or another Python editor.
- Google Gemini API key.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Anu28321/BizInsight-AI.git
```

### Step 2: Open the Project Folder

```bash
cd BizInsight-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure Gemini API

Create a `.streamlit` folder in the project directory.

Inside it, create a file named `secrets.toml`.

Add your Gemini API key:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Replace the placeholder with your own API key. Never upload this file or expose your key publicly.

### Step 7: Run the Application

```bash
streamlit run app.py
```

Open the local application:

```text
http://localhost:8501
```

## 📊 Sample Business Dataset

The project includes a sample sales dataset containing:

- Order ID
- Date
- Product
- Category
- Customer ID
- Quantity
- Sales
- Profit

The sample dataset allows users to explore the platform's analytics and AI features.

## 🧠 Example AI Business Questions

Users can ask questions such as:

- How can I improve my business profit?
- Which product generates the highest revenue?
- What are my best-performing product categories?
- How can I improve customer retention?
- What business strategies can increase sales?

Gemini AI analyzes the business information supplied to it and generates insights and recommendations.

## 🚀 Deployment

The application is deployed using **Streamlit Community Cloud**.

**Live Application:** https://anu28321-bizinsight-ai-app-xrohlm.streamlit.app/

## 🔒 Security Notes

- Gemini API keys are stored using Streamlit Secrets.
- Local secrets are excluded from Git tracking.
- API keys should never be committed to public repositories.
- Current role-based login is a demonstration implementation and should be strengthened before production use.

## 🔮 Future Enhancements

- Integration with live business databases.
- Advanced predictive analytics.
- More accurate customer churn prediction.
- Automated scheduled business reports.
- Multi-user authentication with secure access control.
- Additional AI-powered decision-support capabilities.

## 👨‍💻 Project Information

| Detail | Information |
|---|---|
| Project Name | BizInsight AI |
| Project Type | Business Intelligence Platform |
| Domain | Generative AI & Agentic AI |
| Programming Language | Python |
| AI Integration | Google Gemini |
| Interface | Streamlit |
| Deployment | Streamlit Community Cloud |

## 📜 Conclusion

BizInsight AI demonstrates how Data Analytics, Machine Learning, and Generative AI can work together to transform business data into meaningful information.

The platform provides interactive analytics, predictive capabilities, data exploration, and AI-powered recommendations to support smarter business decisions.

---

**Built with Python, Machine Learning, Streamlit, and Gemini AI.** 🚀
## 📸 Project Screenshots

### Dashboard
![Dashboard](screenshots/dashboard1.png)
![Dashboard](screenshots/dashboard2.png)

### Sales Analytics
![Sales Analytics](screenshots/sales1.png)
![Sales Analytics](screenshots/sales2.png)

### Forecasting
![Forecasting](screenshots/forecasting1.png)
![Forecasting](screenshots/forecasting2.png)
![Forecasting](screenshots/forecasting3.png)

### Gemini AI Insights
![Gemini AI](screenshots/gemini-ai.png)

### User Authentication
![Authentication](screenshots/authentication.png)
