def detect_incidents(cpu_percent, memory_percent, disk_percent):

    incidents = []

    # CPU usage detection
    if cpu_percent >= 90:
        incidents.append({
            "metric": "CPU",
            "value": cpu_percent,
            "severity": "CRITICAL",
            "message": "CPU usage is critically high."
        })

    elif cpu_percent >= 80:
        incidents.append({
            "metric": "CPU",
            "value": cpu_percent,
            "severity": "WARNING",
            "message": "CPU usage is higher than normal."
        })

    # Memory usage detection
    if memory_percent >= 90:
        incidents.append({
            "metric": "Memory",
            "value": memory_percent,
            "severity": "CRITICAL",
            "message": "Memory usage is critically high."
        })

    elif memory_percent >= 80:
        incidents.append({
            "metric": "Memory",
            "value": memory_percent,
            "severity": "WARNING",
            "message": "Memory usage is higher than normal."
        })

    # Disk usage detection
    if disk_percent >= 90:
        incidents.append({
            "metric": "Disk",
            "value": disk_percent,
            "severity": "CRITICAL",
            "message": "Disk usage is critically high."
        })

    elif disk_percent >= 85:
        incidents.append({
            "metric": "Disk",
            "value": disk_percent,
            "severity": "WARNING",
            "message": "Disk space is running low."
        })

    return incidents
