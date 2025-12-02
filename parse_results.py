import re
import json

tests = [
    ('Balanced (50/50 read/write)', 'test1_balanced.txt', 'balanced'),
    ('Write-Heavy (5/95 read/write)', 'test2_writeheavy.txt', 'write'),
    ('Read-Heavy (100% read)', 'test3_readheavy.txt', 'read')
]

results = []
print("\n" + "="*75)
print(f"{'Workload Type':<35} {'Throughput (ops/s)':<25} {'Avg Latency (μs)'}")
print("="*75)

for name, filename, workload_type in tests:
    try:
        with open(filename, 'r') as f:
            content = f.read()
            
        # Extract overall throughput
        throughput_match = re.search(r'\[OVERALL\].*?Throughput\(ops/sec\),\s*(\d+\.?\d*)', content)
        
        # Extract read or update latency depending on workload
        if workload_type == 'read':
            latency_match = re.search(r'\[READ\].*?AverageLatency\(us\),\s*(\d+\.?\d*)', content)
        else:
            # For mixed workloads, use UPDATE latency (more interesting)
            latency_match = re.search(r'\[UPDATE\].*?AverageLatency\(us\),\s*(\d+\.?\d*)', content)
            if not latency_match:  # Fallback to READ if UPDATE not found
                latency_match = re.search(r'\[READ\].*?AverageLatency\(us\),\s*(\d+\.?\d*)', content)
        
        if throughput_match and latency_match:
            throughput = float(throughput_match.group(1))
            latency = float(latency_match.group(1))
            
            results.append({
                'name': name,
                'throughput': throughput,
                'latency': latency,
                'type': workload_type
            })
            
            print(f"{name:<35} {throughput:<25.1f} {latency:.2f}")
        else:
            print(f"{name:<35} ERROR: Could not parse results")
            
    except FileNotFoundError:
        print(f"{name:<35} ERROR: File not found")

print("="*75)

# Calculate performance variance
if len(results) == 3:
    throughputs = [r['throughput'] for r in results]
    max_tp = max(throughputs)
    min_tp = min(throughputs)
    variance = ((max_tp - min_tp) / min_tp) * 100
    print(f"\nPerformance Variance: {variance:.1f}% difference between best and worst")
    print(f"Read-Heavy is {(throughputs[2]/throughputs[0]-1)*100:.1f}% faster than Balanced")
    print(f"Write-Heavy is {(throughputs[1]/throughputs[0]-1)*100:.1f}% faster than Balanced")

# Save results
with open('results.json', 'w') as f:
    json.dump(results, f, indent=2)

print("\n✓ Results saved to results.json")
