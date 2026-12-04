import random,json
random.seed(42)
print(json.dumps([{'email':f'qa{i}@example.invalid','domain':f'host{random.randrange(100000)}.example.invalid'} for i in range(20)],indent=2))
