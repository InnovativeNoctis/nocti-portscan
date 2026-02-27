"""
Class: TCPConnectScanner
Responsibilities:
    - Manage a target host and port range
    - Perform TCP connect scans on the specified ports
    - Handle timeouts and errors
    - Return structured results (ScanResult)
    - Each scan should be performed in a separate thread to allow for concurrent scanning
    - Each scan is a method, e.g. scan_port(port) and scan_range()
"""