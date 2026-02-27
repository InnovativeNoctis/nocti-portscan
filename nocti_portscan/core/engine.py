"""
Class: ScanEngine
Responsibilities:
    - Manage multiple scanners(TCP, future SYN/UDP)
    - Handle concurrency (async tasks or threads)
    - Collect results and aggregate them
    - Keeps CLI separate; this class is purely logic.
"""