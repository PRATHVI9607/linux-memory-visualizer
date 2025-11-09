from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import psutil
import time
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/memory', methods=['GET'])
def get_memory_usage():
    """Get current system memory usage"""
    try:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        return jsonify({
            'virtual_memory': {
                'total': mem.total,
                'available': mem.available,
                'percent': mem.percent,
                'used': mem.used,
                'free': mem.free,
                'active': getattr(mem, 'active', 0),
                'inactive': getattr(mem, 'inactive', 0),
                'buffers': getattr(mem, 'buffers', 0),
                'cached': getattr(mem, 'cached', 0),
                'shared': getattr(mem, 'shared', 0),
            },
            'swap_memory': {
                'total': swap.total,
                'used': swap.used,
                'free': swap.free,
                'percent': swap.percent,
                'sin': swap.sin,
                'sout': swap.sout
            },
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/processes', methods=['GET'])
def get_processes():
    """Get list of processes with memory usage"""
    try:
        limit = request.args.get('limit', default=10, type=int)
        sort_by = request.args.get('sort_by', default='memory', type=str)
        
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'memory_percent', 'cpu_percent', 'status', 'create_time']):
            try:
                pinfo = proc.info
                mem_info = proc.memory_info()
                processes.append({
                    'pid': pinfo['pid'],
                    'name': pinfo['name'],
                    'memory_percent': pinfo['memory_percent'],
                    'memory_rss': mem_info.rss,
                    'memory_vms': mem_info.vms,
                    'cpu_percent': pinfo['cpu_percent'],
                    'status': pinfo['status'],
                    'create_time': pinfo['create_time']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
        
        # Sort processes
        if sort_by == 'memory':
            processes.sort(key=lambda x: x['memory_percent'], reverse=True)
        elif sort_by == 'cpu':
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
        
        return jsonify({
            'processes': processes[:limit],
            'total_count': len(processes),
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/process/<int:pid>', methods=['GET'])
def get_process_details(pid):
    """Get detailed information about a specific process"""
    try:
        proc = psutil.Process(pid)
        mem_info = proc.memory_info()
        mem_percent = proc.memory_percent()
        
        return jsonify({
            'pid': proc.pid,
            'name': proc.name(),
            'status': proc.status(),
            'create_time': proc.create_time(),
            'cpu_percent': proc.cpu_percent(interval=0.1),
            'memory_info': {
                'rss': mem_info.rss,
                'vms': mem_info.vms,
                'shared': getattr(mem_info, 'shared', 0),
                'text': getattr(mem_info, 'text', 0),
                'data': getattr(mem_info, 'data', 0),
            },
            'memory_percent': mem_percent,
            'num_threads': proc.num_threads(),
            'cmdline': proc.cmdline(),
            'timestamp': datetime.now().isoformat()
        }), 200
    except psutil.NoSuchProcess:
        return jsonify({'error': f'Process with PID {pid} not found'}), 404
    except psutil.AccessDenied:
        return jsonify({'error': f'Access denied to process {pid}'}), 403
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/memory/history', methods=['GET'])
def get_memory_history():
    """Get memory usage history (sampled over a short period)"""
    try:
        samples = request.args.get('samples', default=10, type=int)
        interval = request.args.get('interval', default=0.5, type=float)
        
        history = []
        for _ in range(samples):
            mem = psutil.virtual_memory()
            history.append({
                'percent': mem.percent,
                'used': mem.used,
                'available': mem.available,
                'timestamp': datetime.now().isoformat()
            })
            if _ < samples - 1:  # Don't sleep on the last iteration
                time.sleep(interval)
        
        return jsonify({
            'history': history,
            'samples': samples,
            'interval': interval
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/info', methods=['GET'])
def get_system_info():
    """Get general system information"""
    try:
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        
        return jsonify({
            'cpu_count': psutil.cpu_count(logical=True),
            'cpu_count_physical': psutil.cpu_count(logical=False),
            'boot_time': boot_time.isoformat(),
            'platform': psutil.LINUX if hasattr(psutil, 'LINUX') else 'unknown',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/', methods=['GET'])
def index():
    """Root endpoint with API information"""
    return jsonify({
        'name': 'Linux Memory Visualizer API',
        'version': '1.0.0',
        'endpoints': {
            '/api/memory': 'Get current memory usage',
            '/api/processes': 'Get list of processes (params: limit, sort_by)',
            '/api/process/<pid>': 'Get details of a specific process',
            '/api/memory/history': 'Get memory usage history (params: samples, interval)',
            '/api/system/info': 'Get system information',
            '/api/health': 'Health check'
        }
    }), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
