# AWS Serverless Tariff Simulation API

A cloud-native serverless prototype built using **AWS Lambda (Python 3.12)**, **Amazon API Gateway**, **Amazon DynamoDB**, and **AWS SAM (Infrastructure as Code)** to compute and persist palm oil import duty scenarios.

## Architecture
1. **Amazon API Gateway (`POST /simulate`)** receives JSON policy parameters (`bcd_pct`, `cpo_usd_per_mt`, `usd_inr`, `base_demand_mt`).
2. **AWS Lambda (`lambda_function.py`)** calculates landed import cost (₹/MT), retail price pass-through (₹/kg), elasticity-adjusted demand, and customs revenue (₹ Crores).
3. **Amazon DynamoDB (`TariffSimulations`)** persists each simulation audit record using on-demand billing and IAM least-privilege (`DynamoDBCrudPolicy`).
