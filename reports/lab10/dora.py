import statistics,json
hours=[1.5,2,1.2,2.8,1.7,1.6,2.1,1.4]
print(json.dumps({'basis':'scenario from course example, not live deployments','deployments_per_week':len(hours)/4,'lead_time_median_hours':statistics.median(hours),'change_failure_rate':1/len(hours),'recovery_hours':.75},indent=2))
