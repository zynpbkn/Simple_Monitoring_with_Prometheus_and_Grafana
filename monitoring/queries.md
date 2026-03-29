# PromQL Queries – Week 8

## 1. Requests per minute
sum(rate(http_requests_total[1m])) * 60

## 2. Average request duration (5m)
sum(rate(http_request_duration_seconds_sum[5m])) 
/ sum(rate(http_request_duration_seconds_count[5m]))

## 3. Request rate by endpoint
sum by (endpoint) (rate(http_requests_total[1m]))

## 4. Random number
random_number_generated

## 5. Latency percentiles
# p50
histogram_quantile(0.50, sum by (le, endpoint) (rate(http_request_duration_seconds_bucket[5m])))

# p90
histogram_quantile(0.90, sum by (le, endpoint) (rate(http_request_duration_seconds_bucket[5m])))

# p99
histogram_quantile(0.99, sum by (le, endpoint) (rate(http_request_duration_seconds_bucket[5m])))