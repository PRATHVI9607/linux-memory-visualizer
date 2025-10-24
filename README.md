# Linux Memory Visualizer - Backend

A Flask-based REST API for monitoring Linux system memory usage and process information.

## Features

- **Real-time Memory Monitoring**: Get current virtual and swap memory usage
- **Process Information**: List all processes with memory and CPU usage
- **Process Details**: Get detailed information about specific processes
- **Memory History**: Sample memory usage over time
- **System Information**: Get general system information

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Server

```bash
python app.py
```

The server will start on `http://0.0.0.0:5000`

## API Endpoints

### GET `/api/memory`
Get current system memory usage (virtual and swap memory).

**Response:**
```json
{
  "virtual_memory": {
    "total": 16777216000,
    "available": 8388608000,
    "percent": 50.0,
    "used": 8388608000,
    "free": 4194304000,
    "active": 6291456000,
    "inactive": 2097152000,
    "buffers": 524288000,
    "cached": 2097152000,
    "shared": 1048576000
  },
  "swap_memory": {
    "total": 4294967296,
    "used": 1073741824,
    "free": 3221225472,
    "percent": 25.0,
    "sin": 0,
    "sout": 0
  },
  "timestamp": "2025-10-24T19:25:00"
}
```

### GET `/api/processes`
Get list of processes with memory usage.

**Query Parameters:**
- `limit` (default: 10): Number of processes to return
- `sort_by` (default: "memory"): Sort by "memory" or "cpu"

**Response:**
```json
{
  "processes": [
    {
      "pid": 1234,
      "name": "chrome",
      "memory_percent": 5.2,
      "memory_rss": 524288000,
      "memory_vms": 1048576000,
      "cpu_percent": 2.5,
      "status": "running",
      "create_time": 1729779300
    }
  ],
  "total_count": 150,
  "timestamp": "2025-10-24T19:25:00"
}
```

### GET `/api/process/<pid>`
Get detailed information about a specific process.

**Response:**
```json
{
  "pid": 1234,
  "name": "chrome",
  "status": "running",
  "create_time": 1729779300,
  "cpu_percent": 2.5,
  "memory_info": {
    "rss": 524288000,
    "vms": 1048576000,
    "shared": 104857600,
    "text": 52428800,
    "data": 209715200
  },
  "memory_percent": 5.2,
  "num_threads": 12,
  "cmdline": ["/usr/bin/chrome"],
  "timestamp": "2025-10-24T19:25:00"
}
```

### GET `/api/memory/history`
Get memory usage history sampled over time.

**Query Parameters:**
- `samples` (default: 10): Number of samples to collect
- `interval` (default: 0.5): Interval between samples in seconds

**Response:**
```json
{
  "history": [
    {
      "percent": 50.0,
      "used": 8388608000,
      "available": 8388608000,
      "timestamp": "2025-10-24T19:25:00"
    }
  ],
  "samples": 10,
  "interval": 0.5
}
```

### GET `/api/system/info`
Get general system information.

**Response:**
```json
{
  "cpu_count": 8,
  "cpu_count_physical": 4,
  "boot_time": "2025-10-24T10:00:00",
  "platform": "linux",
  "timestamp": "2025-10-24T19:25:00"
}
```

### GET `/api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-10-24T19:25:00"
}
```

## Development

The API uses Flask with CORS enabled for cross-origin requests. In production, update the CORS settings in `app.py` to restrict origins to your frontend URL.

## Notes

- All memory values are in bytes
- Timestamps are in ISO 8601 format
- The API uses `psutil` library which works cross-platform but is optimized for Linux
- Some memory attributes (like `active`, `inactive`, `buffers`, `cached`) may not be available on non-Linux systems
