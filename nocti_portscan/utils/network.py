from typing import Optional
import ipaddress
import string
import re
import socket

# =========================
# IP Validation
# =========================
def is_valid_ip(address: str) -> bool:
    """
    Purpose:
        - Validate whether a string is a valid IPv4 or IPv6 address
    Responsibilities:
        - Use the standard library (ipaddress)
        - Return True for valid IPs
        - Return False for invalid IPs
        - Never raise exceptions outward
    Why it exists:
        - Centralize IP validation logic
        - Ensure consistent behavior across the application
        - Handle edge cases and invalid inputs gracefully
    """
    if not isinstance(address, str):
        return False

    ip_address_str = address.strip()

    try:
        ipaddress.ip_address(ip_address_str)
        return True
    except ValueError:
        return False

# =========================
# Hostname Validation
# =========================
def is_valid_hostname(hostname: str) -> bool:
    """
    Purpose:
        - Basic validation for domain/hostname format
        - Ensure it meets common criteria (length, allowed characters)
        - Not a comprehensive DNS validation, but a quick check to filter out obvious invalid inputs
    Responsibilities:
        - Check length (1-253 characters)
        - Validate allowed characters (letters, digits, hyphens)
        - Ensure it follows hostname rules (no leading/trailing hyphens, no consecutive dots)
        - Return boolean only
    Why it exists:
        - Provide a simple way to validate hostnames before attempting resolution
        - Avoid unnecessary DNS lookups for clearly invalid inputs
        - Improve user experience by catching errors early
    Notes:
        - Optional: use `string.ascii_letters` and `string.digits` if you prefer non-regex validation
    """
    if not isinstance(hostname, str):
        return False

    hostname = hostname.strip().lower()

    if len(hostname) == 0 or len(hostname) > 253:
        return False

    # Regular expression according to RFC 1035 for hostname labels
    hostname_regex = re.compile(
        r'^([a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)*'
        r'([a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)$'
    )
    return bool(hostname_regex.fullmatch(hostname))

# =========================
# Hostname Resolution
# =========================
def resolve_hostname(hostname: str) -> Optional[str]:
    """
    Purpose:
        - Convert hostname to IP address
    Responsibilities:
        - Perform DNS resolution
        - Return resolved IP as string
        - Return None if resolution fails
        - Handle socket errors internally
    Why it exists:
        - Abstract away DNS resolution logic
        - Provide a consistent interface for getting IP addresses from hostnames
        - Allow the rest of the application to work with IPs without worrying about resolution details
    """
    if not is_valid_hostname(hostname):
        return None

    try:
        return socket.gethostbyname(hostname)
    except (socket.gaierror, UnicodeError):
        return None

# =========================
# Target Normalization
# =========================
def normalize_target(target: str) -> Optional[str]:
    """
    Purpose:
        - Accept user input and return a clean IP address
    Responsibilities:
        - Validate if input is an IP or hostname
        - Return resolved IP for hostnames
        - Return None for invalid inputs
        - Strip whitespace and handle common input issues
        - Normalize IP formatting (IPv6 compressed)
        - Handle edge cases like brackets or ports in IPv6/IPv4
    Why it exists:
        - Centralize target normalization for the scanning engine
        - Ensure consistent handling of user input across the application
    """
    if not isinstance(target, str):
        return None

    target = target.strip()

    # Remove brackets (IPv6) and ports
    if target.startswith('[') and ']' in target:
        target = target[1:target.index(']')]
    elif ':' in target and target.count(':') == 1:
        target = target.split(':')[0]

    # Check if target is a valid IP
    if is_valid_ip(target):
        try:
            ip_obj = ipaddress.ip_address(target)
            return ip_obj.compressed
        except ValueError:
            return None

    # Check if target is a valid hostname
    if is_valid_hostname(target):
        resolved_ip = resolve_hostname(target)
        if resolved_ip and is_valid_ip(resolved_ip):
            try:
                ip_obj = ipaddress.ip_address(resolved_ip)
                return ip_obj.compressed
            except ValueError:
                return None
        return None

    return None

# =========================
# Port Validation
# =========================
def is_port_valid(port: int) -> bool:
    """
    Purpose:
        - Validate port numbers
    Responsibilities:
        - Ensure port is in range 1-65535
        - Reject invalid values
        - Return boolean only
    Why it exists:
        - Centralize port validation logic
        - Prevent invalid port numbers from being used in scans
    """
    if not isinstance(port, int):
        return False
    return 1 <= port <= 65535

# =========================
# Parse Port Range
# =========================
def parse_port_range(port_input: str) -> list[int]:
    """
    Purpose:
        - Convert user input for ports into a list of integers
    Responsibilities:
        - Accept formats like "80", "20-25", "22,80,443"
        - Validate each port number
        - Expand ranges
        - Remove duplicates and sort the final list
        - Handle invalid formats gracefully
    Why it exists:
        - Provide a flexible way for users to specify ports
        - Ensure that only valid ports are processed in scans
    """
    if not isinstance(port_input, str):
        return []

    port_input = port_input.strip()
    if not port_input:
        return []

    ports: set[int] = set()

    for part in port_input.split(","):
        part = part.strip()
        if not part:
            continue

        # Handle range (e.g., "20-25")
        if "-" in part:
            if part.count("-") != 1:
                continue

            start_str, end_str = part.split("-")
            start_str = start_str.strip()
            end_str = end_str.strip()

            try:
                start = int(start_str)
                end = int(end_str)
            except ValueError:
                continue

            if is_port_valid(start) and is_port_valid(end) and start <= end:
                ports.update(range(start, end + 1))
            continue

        # Handle single port (e.g., "80")
        try:
            port = int(part)
        except ValueError:
            continue

        if is_port_valid(port):
            ports.add(port)

    return sorted(ports)

# =========================
# Chunk Ports for Concurrency
# =========================
def chunk_ports(ports: list[int], chunk_size: int) -> list[list[int]]:
    """
    Purpose:
        - Split a list of ports into chunks for batching/concurrency
    Responsibilities:
        - Even chunking based on the specified size
        - Preserve order
        - No data loss
        - Handle edge cases
    Why it exists:
        - Facilitate concurrent scanning
        - Improve performance by allowing multiple ports to be scanned simultaneously
    """
    if not isinstance(ports, list) or len(ports) == 0:
        return []
    if not isinstance(chunk_size, int) or chunk_size <= 0:
        return []

    # Validate each port
    for port in ports:
        if not isinstance(port, int) or not is_port_valid(port):
            return []

    # If chunk size is larger than list, return the full list as one chunk
    if chunk_size >= len(ports):
        return [ports[:]]

    # Split into chunks
    chunks: list[list[int]] = []
    for i in range(0, len(ports), chunk_size):
        chunks.append(ports[i:i + chunk_size])

    return chunks