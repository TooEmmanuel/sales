GlobalMart Dashboard Package

Run locally on Windows:
py -m pip install -r requirements.txt
py -m streamlit run app.py

Report pages:
1. Sales Overview
2. Regional Performance
3. Product Analysis
4. Order Analysis
5. Executive Summary

Data quality notes:
- 65 invalid order dates were moved to Order_Date_Raw and left blank in Order_Date for time analysis.
- 5 invalid quantity values were moved to Quantity_Raw and left blank in Quantity.
- No customer field exists in the dataset, so Customer Analysis was replaced with Order Analysis.
