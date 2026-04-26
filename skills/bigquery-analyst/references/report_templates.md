# Report Templates

## Revenue Report

**Title**: Revenue Report - {period}
**Trigger**: "revenue report", "show revenue", "how much revenue"

### Structure
```
Revenue Report - {period}
Generated: {timestamp}

Summary:
- Total Revenue: ${amount}
- Transaction Count: {count}
- Average Order Value: ${aov}
- Refund Rate: {rate}%

By Region:
- US-East: ${amount}
- US-West: ${amount}
- EU: ${amount}
- APAC: ${amount}

Top Products:
1. {product}: ${amount}
2. {product}: ${amount}
3. {product}: ${amount}
```

## GMV Report

**Title**: GMV Report - {period}
**Trigger**: "gmv report", "show gmv", "gross merchandise value"

### Structure
```
GMV Report - {period}
Generated: {timestamp}

Summary:
- Total GMV: ${amount}
- Revenue (completed): ${amount}
- Pending: ${amount}
- Refunded: ${amount}
- Failed: ${amount}

GMV vs Revenue Gap: ${amount} ({percentage}%)
```

## Transaction Report

**Title**: Transaction Report - {period}
**Trigger**: "transaction report", "transaction summary", "how many transactions"

### Structure
```
Transaction Report - {period}
Generated: {timestamp}

Summary:
- Total Transactions: {count}
- Completed: {count} ({percentage}%)
- Pending: {count} ({percentage}%)
- Refunded: {count} ({percentage}%)
- Failed: {count} ({percentage}%)

By Payment Method:
- Credit Card: {count}
- Bank Transfer: {count}
- Digital Wallet: {count}
```

## Customer Report

**Title**: Customer Report - {period}
**Trigger**: "customer report", "customer analysis", "active customers"

### Structure
```
Customer Report - {period}
Generated: {timestamp}

Summary:
- Active Customers: {count}
- New Customers: {count}
- Customer by Segment:
  - Enterprise: {count}
  - SMB: {count}
  - Consumer: {count}

Top Customers by Revenue:
1. {customer}: ${amount}
2. {customer}: ${amount}
3. {customer}: ${amount}
```

## Daily Trends Report

**Title**: Daily Trends - {period}
**Trigger**: "daily trends", "trend report", "performance over time"

### Structure
```
Daily Trends - {period}
Generated: {timestamp}

Summary:
- Average Daily Revenue: ${amount}
- Average Daily Transactions: {count}
- Best Day: {date} (${amount})
- Worst Day: {date} (${amount})

Recent Days:
- {date}: ${revenue} ({count} transactions)
- {date}: ${revenue} ({count} transactions)
- {date}: ${revenue} ({count} transactions)
```
