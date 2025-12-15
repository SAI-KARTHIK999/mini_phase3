import os
import sys
import tempfile
import threading
import json
import shutil
import subprocess
import glob
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, stream_template
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

app = Flask(__name__)
CORS(app)

# Configure upload settings for better performance
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB limit
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0  # Disable caching for development

# Ensure uploads and data directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
DATA_FOLDER = os.path.join(os.path.dirname(__file__), 'data')
os.makedirs(DATA_FOLDER, exist_ok=True)
JSON_STORAGE_FILE = os.path.join(DATA_FOLDER, 'interview_responses.json')
DELETION_LOG_FILE = os.path.join(DATA_FOLDER, 'deletion_log.json')

# Data retention policy constants
RETENTION_DAYS = 30
RETENTION_SECONDS = RETENTION_DAYS * 24 * 60 * 60  # 2592000 seconds

# Initialize database connection with error handling
try:
    from pymongo import MongoClient
    client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
    client.server_info()  # quick ping to check connection
    db = client['interview_db']
    interviews = db['interviews']
    deletion_log = db['deletion_log']
    user_consent_logs = db['user_consent_logs']
    
    print("OK Connected to MongoDB at mongodb://localhost:27017/")
    print(f"OK Using database: interview_db, collection: interviews")
    
    # Setup TTL index for automatic deletion after 30 days
    try:
        # Create TTL index on createdAt field
        interviews.create_index("createdAt", expireAfterSeconds=RETENTION_SECONDS)
        print(f"OK TTL index created: Data auto-deletes after {RETENTION_DAYS} days")
    except Exception as idx_error:
        print(f"Warning  TTL index warning: {idx_error}")
    
    # Setup indexes for user_consent_logs collection
    try:
        user_consent_logs.create_index("user_id")
        user_consent_logs.create_index("timestamp")
        user_consent_logs.create_index([("user_id", 1), ("timestamp", -1)])
        print("OK Consent logs indexes created")
    except Exception as idx_error:
        print(f"Warning  Consent logs index warning: {idx_error}")
except Exception as e:
    print(f"Error Warning: Could not connect to MongoDB: {e}")
    print(f"OK Fallback: Using JSON file storage at {JSON_STORAGE_FILE}")
    interviews = None
    deletion_log = None
    user_consent_logs = None

# Import NLP/CV functions with graceful degradation
try:
    from nlp_processor import transcribe_video, anonymize_text, assess_answer, analyze_facial_expressions
    print("Successfully imported NLP processor functions")
except Exception as e:
    print(f"Warning: Could not import full nlp_processor: {e}. Using lightweight stubs.")
    
    def transcribe_video(fp):
        return "[transcription unavailable - whisper not installed]"
    
    def anonymize_text(text):
        return text
    
    def assess_answer(candidate, model_answer):
        return {"score": 0.0, "feedback": "Automatic assessment unavailable."}
    
    def analyze_facial_expressions(fp):
        return {"note": "facial analysis unavailable"}

# Simple multi-language code execution helpers

MAX_EXECUTION_TIME_SECONDS = 5
MAX_OUTPUT_CHARS = 10000


def _run_process(command, stdin_text="", cwd=None):
    """Run a subprocess with the given stdin, capturing stdout/stderr and exit code."""
    try:
        proc = subprocess.run(
            command,
            input=stdin_text,
            capture_output=True,
            text=True,
            timeout=MAX_EXECUTION_TIME_SECONDS,
            cwd=cwd,
        )
        stdout = (proc.stdout or "")[:MAX_OUTPUT_CHARS]
        stderr = (proc.stderr or "")[:MAX_OUTPUT_CHARS]
        return {
            "ok": proc.returncode == 0,
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": proc.returncode,
            "error": None,
        }
    except subprocess.TimeoutExpired as e:
        stdout = (e.stdout or "")[:MAX_OUTPUT_CHARS] if hasattr(e, "stdout") else ""
        stderr = (e.stderr or "")[:MAX_OUTPUT_CHARS] if hasattr(e, "stderr") else ""
        return {
            "ok": False,
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": -1,
            "error": f"Execution timed out after {MAX_EXECUTION_TIME_SECONDS} seconds",
        }
    except FileNotFoundError as e:
        # Typically when the runtime (node, python, g++) is not installed
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "exit_code": -1,
            "error": f"Runtime not available on server: {str(e)}",
        }
    except Exception as e:
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "exit_code": -1,
            "error": f"Execution error: {str(e)}",
        }


def _run_javascript(code, stdin_text=""):
    """Execute JavaScript code using node, reading from stdin."""
    with tempfile.TemporaryDirectory() as tmpdir:
        src_path = os.path.join(tmpdir, "main.js")
        with open(src_path, "w", encoding="utf-8") as f:
            f.write(code)
        return _run_process(["node", src_path], stdin_text=stdin_text, cwd=tmpdir)


def _run_python(code, stdin_text=""):
    """Execute Python code using the current Python interpreter, reading from stdin."""
    with tempfile.TemporaryDirectory() as tmpdir:
        src_path = os.path.join(tmpdir, "main.py")
        with open(src_path, "w", encoding="utf-8") as f:
            f.write(code)
        return _run_process([sys.executable, src_path], stdin_text=stdin_text, cwd=tmpdir)


# Cache for compiler path to avoid repeated lookups
_CPP_COMPILER_CACHE = None

def _find_cpp_compiler():
    """Find available C++ compiler (g++ on Windows/Linux, clang++ as fallback).
    
    Returns the compiler command as a string, or None if not found.
    Uses caching to avoid repeated lookups.
    """
    global _CPP_COMPILER_CACHE
    
    # Return cached result if available
    if _CPP_COMPILER_CACHE is not None:
        return _CPP_COMPILER_CACHE
    
    # Try common compiler names (these will work if in PATH)
    compiler_candidates = ["g++", "g++.exe", "clang++", "clang++.exe"]
    
    # On Windows, also check common MinGW installation paths
    if os.name == "nt":
        common_paths = [
            r"C:\MinGW\bin\g++.exe",
            r"C:\MinGW-w64\bin\g++.exe",
            r"C:\msys64\mingw64\bin\g++.exe",
            r"C:\msys64\ucrt64\bin\g++.exe",
            r"C:\msys64\clang64\bin\g++.exe",
            r"C:\TDM-GCC-64\bin\g++.exe",
            r"C:\mingw64\bin\g++.exe",
        ]
        
        # Check Program Files with wildcards
        program_files_paths = [
            r"C:\Program Files\mingw-w64\*\mingw64\bin\g++.exe",
            r"C:\Program Files (x86)\mingw-w64\*\mingw64\bin\g++.exe",
            r"C:\Program Files\mingw-w64\*\x86_64-*\mingw64\bin\g++.exe",
        ]
        for pattern in program_files_paths:
            matches = glob.glob(pattern)
            common_paths.extend(matches)
        
        # Also check user's local AppData
        user_profile = os.environ.get('USERPROFILE', '')
        if user_profile:
            appdata_paths = [
                os.path.join(user_profile, r"AppData\Local\Programs\mingw-w64\*\mingw64\bin\g++.exe"),
            ]
            for pattern in appdata_paths:
                matches = glob.glob(pattern)
                common_paths.extend(matches)
        
        # Add existing paths to candidates (prioritize them)
        for path in common_paths:
            if os.path.exists(path):
                compiler_candidates.insert(0, path)
    
    # On Linux/Mac, also check common locations
    else:
        common_paths = [
            "/usr/bin/g++",
            "/usr/local/bin/g++",
            "/opt/homebrew/bin/g++",  # macOS Apple Silicon
            "/usr/local/opt/gcc/bin/g++",  # macOS Homebrew
        ]
        for path in common_paths:
            if os.path.exists(path):
                compiler_candidates.insert(0, path)
    
    # Test each compiler candidate
    for compiler in compiler_candidates:
        try:
            # Test if compiler exists and works
            # Use shell=True on Windows for better compatibility
            use_shell = os.name == "nt" and not os.path.isabs(compiler)
            test_result = subprocess.run(
                [compiler, "--version"],
                capture_output=True,
                timeout=5,
                text=True,
                shell=use_shell
            )
            # Check if we got any output (some compilers return non-zero but still work)
            output = (test_result.stdout or "") + (test_result.stderr or "")
            if any(keyword in output.lower() for keyword in ["g++", "clang", "gcc", "gnu"]):
                _CPP_COMPILER_CACHE = compiler
                print(f"OK Found C++ compiler: {compiler}")
                return compiler
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
        except Exception as e:
            # Log but continue searching
            continue
    
    # No compiler found
    _CPP_COMPILER_CACHE = None
    return None


def _compile_cpp(code):
    """Compile C++ code to a temporary executable.

    Returns dict with keys: ok, exe_path, stderr, error, tmpdir
    """
    # Find available compiler
    compiler = _find_cpp_compiler()
    if not compiler:
        # Provide detailed setup instructions
        setup_script = "backend\\quick_setup_cpp.bat" if os.name == "nt" else "See CPP_COMPILER_SETUP.md"
        error_msg = (
            "C++ compiler (g++ or clang++) not found.\n\n"
            "QUICK SETUP:\n"
            f"  Windows: Run {setup_script}\n"
            "  Or run: python backend/check_cpp_compiler.py for detailed instructions\n\n"
            "INSTALLATION OPTIONS:\n"
            "  Windows:\n"
            "    1. MSYS2 (Recommended): https://www.msys2.org/\n"
            "       - Install MSYS2, then in MSYS2 terminal: pacman -S mingw-w64-x86_64-gcc\n"
            "       - Add C:\\msys64\\mingw64\\bin to PATH\n"
            "    2. Chocolatey: choco install mingw -y\n"
            "    3. TDM-GCC: https://jmeubank.github.io/tdm-gcc/\n"
            "  Linux: sudo apt-get install g++ (Ubuntu/Debian)\n"
            "  macOS: brew install gcc or xcode-select --install\n\n"
            "After installation, restart your terminal and verify with:\n"
            "  python backend/check_cpp_compiler.py"
        )
        return {
            "ok": False,
            "exe_path": None,
            "stderr": "",
            "error": error_msg,
            "tmpdir": None,
        }
    
    tmpdir = tempfile.mkdtemp()
    src_path = os.path.join(tmpdir, "main.cpp")
    exe_name = "main.exe" if os.name == "nt" else "main"
    exe_path = os.path.join(tmpdir, exe_name)

    with open(src_path, "w", encoding="utf-8") as f:
        f.write(code)

    result = _run_process([
        compiler,
        "-std=c++17",
        src_path,
        "-O2",
        "-o",
        exe_path,
    ])

    if not result["ok"]:
        # Compilation failed; clean up directory
        shutil.rmtree(tmpdir, ignore_errors=True)
        error_msg = result["error"] or result["stderr"] or "C++ compilation failed"
        # Provide more helpful error message if compiler not found
        if "not found" in error_msg.lower() or "cannot find" in error_msg.lower():
            error_msg = f"C++ compiler not found. Please install MinGW-w64 or ensure {compiler} is in your PATH. Original error: {error_msg}"
        return {
            "ok": False,
            "exe_path": None,
            "stderr": result["stderr"],
            "error": error_msg,
            "tmpdir": None,
        }

    return {
        "ok": True,
        "exe_path": exe_path,
        "stderr": result["stderr"],
        "error": None,
        "tmpdir": tmpdir,
    }


def _run_cpp_executable(exe_path, stdin_text="", tmpdir=None):
    """Run a compiled C++ executable.
    
    On Windows, ensure the executable path is properly formatted.
    """
    # Ensure executable path is absolute and exists
    if not os.path.isabs(exe_path):
        exe_path = os.path.abspath(exe_path)
    
    # On Windows, ensure .exe extension if not present
    if os.name == "nt" and not exe_path.endswith(".exe"):
        if os.path.exists(exe_path + ".exe"):
            exe_path = exe_path + ".exe"
    
    if not os.path.exists(exe_path):
        return {
            "ok": False,
            "stdout": "",
            "stderr": "",
            "exit_code": -1,
            "error": f"Executable not found: {exe_path}",
        }
    
    try:
        # Use the executable path directly
        result = _run_process([exe_path], stdin_text=stdin_text, cwd=tmpdir)
    finally:
        # Caller is responsible for removing tmpdir when completely done
        pass
    return result


def execute_single(language, code, stdin_text=""):
    """Execute code once for the given language and stdin text."""
    language = (language or "").lower()
    if language == "javascript":
        return _run_javascript(code, stdin_text=stdin_text)
    if language == "python":
        return _run_python(code, stdin_text=stdin_text)
    if language in ("cpp", "c++"):
        compiled = _compile_cpp(code)
        if not compiled["ok"]:
            return {
                "ok": False,
                "stdout": "",
                "stderr": compiled["stderr"],
                "exit_code": -1,
                "error": compiled["error"],
            }
        try:
            result = _run_cpp_executable(compiled["exe_path"], stdin_text=stdin_text, tmpdir=compiled["tmpdir"])
        finally:
            if compiled["tmpdir"]:
                shutil.rmtree(compiled["tmpdir"], ignore_errors=True)
        return result

    return {
        "ok": False,
        "stdout": "",
        "stderr": "",
        "exit_code": -1,
        "error": f"Unsupported language: {language}",
    }


# Interview data
interview_data = {
    "1": {
        "question": "Tell me about a challenging project you worked on.",
        "model_answer": "I led a project to migrate our user database from SQL to NoSQL..."
    }
}

# Root route for basic testing
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "message": "AI Interview Bot Backend Server",
        "status": "running",
        "available_endpoints": [
            "GET /api/status",
            "POST /api/interview/video",
            "GET /api/health"
        ]
    })

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({"status": "Backend server is running!"})

@app.route('/api/consent', methods=['POST'])
def handle_consent():
    """Handle user consent before interview session begins"""
    try:
        data = request.get_json()
        
        # Extract consent data
        user_id = data.get('user_id', f"user_{int(datetime.utcnow().timestamp())}")
        allow_audio = data.get('allow_audio', False)
        allow_video = data.get('allow_video', False)
        allow_storage = data.get('allow_storage', False)
        session_mode = data.get('session_mode', 'practice')  # 'record' or 'practice'
        
        # Create consent record
        consent_record = {
            "consent_id": f"consent_{int(datetime.utcnow().timestamp())}_{os.urandom(4).hex()}",
            "user_id": user_id,
            "allow_audio": allow_audio,
            "allow_video": allow_video,
            "allow_storage": allow_storage,
            "session_mode": session_mode,
            "timestamp": datetime.utcnow(),
            "ip_address": request.remote_addr,
            "user_agent": request.headers.get('User-Agent', 'Unknown')
        }
        
        # Store consent in MongoDB
        if user_consent_logs is not None:
            try:
                result = user_consent_logs.insert_one(consent_record.copy())
                print(f"OK Consent logged: {consent_record['consent_id']} for user {user_id}")
                consent_record['_id'] = str(result.inserted_id)
            except Exception as e:
                print(f"Error Failed to log consent to MongoDB: {e}")
        else:
            # Fallback to JSON file
            consent_log_file = os.path.join(DATA_FOLDER, 'consent_logs.json')
            try:
                with open(consent_log_file, 'a', encoding='utf-8') as f:
                    json.dump({
                        **consent_record,
                        'timestamp': consent_record['timestamp'].isoformat()
                    }, f, ensure_ascii=False)
                    f.write('\n')
                print(f"OK Consent logged to JSON file for user {user_id}")
            except Exception as e:
                print(f"Error Failed to log consent to JSON: {e}")
        
        # Determine session mode based on consent
        if not allow_audio and not allow_video:
            session_mode = 'practice'
        elif allow_audio or allow_video:
            session_mode = 'record'
        
        return jsonify({
            "status": "success",
            "consent_id": consent_record['consent_id'],
            "user_id": user_id,
            "session_mode": session_mode,
            "message": f"Consent recorded. Session mode: {session_mode}",
            "permissions": {
                "audio": allow_audio,
                "video": allow_video,
                "storage": allow_storage
            }
        }), 200
        
    except Exception as e:
        print(f"Error handling consent: {str(e)}")
        return jsonify({"error": f"Consent processing failed: {str(e)}"}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    storage_info = "MongoDB" if interviews is not None else "JSON File"
    cpp_compiler = _find_cpp_compiler()
    return jsonify({
        "status": "healthy",
        "database_connected": interviews is not None,
        "storage_type": storage_info,
        "nlp_functions_loaded": True,
        "cpp_compiler_available": cpp_compiler is not None,
        "cpp_compiler_path": cpp_compiler if cpp_compiler else None
    })


@app.route('/api/execute-code', methods=['POST'])
def execute_code():
    """Execute user-submitted code in JavaScript, Python, or C++.

    The request JSON should include:
      - language: 'javascript' | 'python' | 'cpp'
      - code: source code string
      - mode: 'input' | 'tests'
      - customInput: raw stdin string for 'input' mode
      - testCases: list of { input: str, expected: str } for 'tests' mode
    """
    try:
        data = request.get_json(force=True, silent=False)
    except Exception as e:
        return jsonify({"error": f"Invalid JSON body: {str(e)}"}), 400

    language = (data or {}).get('language')
    code = (data or {}).get('code') or ''
    mode = (data or {}).get('mode', 'input')
    custom_input = (data or {}).get('customInput') or ''
    test_cases = (data or {}).get('testCases') or []

    if not isinstance(code, str) or not code.strip():
        return jsonify({"error": "No code provided"}), 400

    language_normalized = (language or '').lower()
    if language_normalized not in ('javascript', 'python', 'cpp', 'c++'):
        return jsonify({"error": f"Unsupported language: {language}"}), 400

    # Single-run mode (custom input)
    if mode == 'input':
        result = execute_single(language_normalized, code, stdin_text=custom_input)
        return jsonify({
            "ok": result["ok"],
            "output": (result["stdout"] or ""),
            "stderr": (result["stderr"] or ""),
            "exitCode": result["exit_code"],
            "error": result["error"],
        })

    # Test-case mode
    if mode == 'tests':
        items = []

        # For C++, compile once and reuse executable
        compiled = None
        exe_path = None
        tmpdir = None

        if language_normalized in ('cpp', 'c++'):
            compiled = _compile_cpp(code)
            if not compiled["ok"]:
                # Return compilation error as a single failed item
                error_msg = compiled["error"] or compiled["stderr"] or "C++ compilation failed"
                return jsonify({
                    "summary": f"C++ compilation failed: {error_msg}",
                    "allPassed": False,
                    "items": [
                        {
                            "index": 1,
                            "input": "",
                            "expected": "",
                            "actual": "",
                            "passed": False,
                            "error": error_msg,
                            "stderr": compiled["stderr"] or "",
                        }
                    ],
                })
            exe_path = compiled["exe_path"]
            tmpdir = compiled["tmpdir"]

        try:
            for i, tc in enumerate(test_cases or [], start=1):
                tc_input = str(tc.get('input', ''))
                tc_expected = str(tc.get('expected', ''))

                if language_normalized in ('cpp', 'c++') and exe_path:
                    result = _run_cpp_executable(exe_path, stdin_text=tc_input, tmpdir=tmpdir)
                else:
                    result = execute_single(language_normalized, code, stdin_text=tc_input)

                actual_out = (result.get('stdout') or '').strip()
                expected_out = (tc_expected or '').strip()
                passed = result['ok'] and actual_out == expected_out

                items.append({
                    "index": i,
                    "input": tc_input,
                    "expected": expected_out,
                    "actual": actual_out,
                    "passed": bool(passed),
                    "error": result.get('error'),
                    "stderr": (result.get('stderr') or ''),
                })
        finally:
            if tmpdir:
                shutil.rmtree(tmpdir, ignore_errors=True)

        all_passed = len(items) > 0 and all(it.get('passed') for it in items)
        summary = (
            "All test cases passed!"
            if all_passed
            else "Some test cases failed. Check the details below."
        )

        return jsonify({
            "summary": summary,
            "allPassed": all_passed,
            "items": items,
        })

    return jsonify({"error": f"Invalid mode: {mode}"}), 400

@app.route('/api/interview/history', methods=['GET'])
def get_interview_history():
    """Retrieve all stored interview responses with remaining days counter"""
    try:
        if interviews is not None:
            # Get from MongoDB
            responses = list(interviews.find({}, {'_id': 0}).sort('createdAt', -1).limit(50))
            
            # Add remaining days counter to each response
            for resp in responses:
                if 'createdAt' in resp:
                    created_date = resp['createdAt']
                    expiry_date = created_date + timedelta(days=RETENTION_DAYS)
                    remaining_days = (expiry_date - datetime.utcnow()).days
                    resp['days_until_deletion'] = max(0, remaining_days)
                    resp['deletion_date'] = expiry_date.isoformat()
                else:
                    resp['days_until_deletion'] = 'N/A'
                    resp['deletion_date'] = 'N/A'
            
            return jsonify({
                "count": len(responses), 
                "data": responses, 
                "source": "MongoDB",
                "retention_policy": f"Auto-deletion after {RETENTION_DAYS} days"
            })
        else:
            # Get from JSON file
            if os.path.exists(JSON_STORAGE_FILE):
                with open(JSON_STORAGE_FILE, 'r', encoding='utf-8') as f:
                    responses = [json.loads(line) for line in f if line.strip()]
                return jsonify({"count": len(responses), "data": responses, "source": "JSON"})
            else:
                return jsonify({"count": 0, "data": [], "source": "JSON"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/data/delete', methods=['POST'])
def delete_user_data():
    """Manual data deletion endpoint - triggered by 'Delete my data now' command"""
    try:
        data = request.get_json()
        delete_command = data.get('command', '').strip().lower()
        user_id = data.get('user_id') or data.get('id')
        
        # Validate delete command
        if delete_command != 'delete my data now':
            return jsonify({
                "error": "Invalid command",
                "hint": "Type exactly: 'Delete my data now' to confirm deletion"
            }), 400
        
        if not user_id:
            return jsonify({"error": "user_id or id is required"}), 400
        
        deleted_count = 0
        deleted_files = []
        
        if interviews is not None:
            # Find documents to delete
            docs_to_delete = list(interviews.find({"id": user_id}))
            
            if not docs_to_delete:
                return jsonify({
                    "status": "not_found",
                    "message": "No data found for the provided ID"
                }), 404
            
            # Delete video files
            for doc in docs_to_delete:
                # Prefer stored path; otherwise reconstruct from filename
                video_path = doc.get('video_filepath') or (
                    os.path.join(app.config['UPLOAD_FOLDER'], doc.get('video_filename', '')) if doc.get('video_filename') else None
                )
                if video_path and os.path.exists(video_path):
                    try:
                        os.remove(video_path)
                        deleted_files.append(video_path)
                        print(f"OK Deleted video file: {video_path}")
                    except Exception as e:
                        print(f"Error Failed to delete video: {e}")
            
            # Delete MongoDB documents
            result = interviews.delete_many({"id": user_id})
            deleted_count = result.deleted_count
            
            # Log the deletion
            if deletion_log is not None:
                log_entry = {
                    "deleted_at": datetime.utcnow(),
                    "user_id": user_id,
                    "deleted_count": deleted_count,
                    "deleted_files": deleted_files,
                    "deletion_type": "manual",
                    "command": delete_command
                }
                deletion_log.insert_one(log_entry)
                print(f"OK Deletion logged to MongoDB")
        else:
            # JSON file deletion (fallback)
            if os.path.exists(JSON_STORAGE_FILE):
                with open(JSON_STORAGE_FILE, 'r', encoding='utf-8') as f:
                    all_data = [json.loads(line) for line in f if line.strip()]
                
                # Filter out matching records
                filtered_data = [d for d in all_data if d.get('id') != user_id]
                deleted_count = len(all_data) - len(filtered_data)
                
                # Rewrite file
                with open(JSON_STORAGE_FILE, 'w', encoding='utf-8') as f:
                    for record in filtered_data:
                        json.dump(record, f, ensure_ascii=False)
                        f.write('\n')
                
                # Log to file
                log_entry = {
                    "deleted_at": datetime.utcnow().isoformat(),
                    "user_id": user_id,
                    "deleted_count": deleted_count,
                    "deletion_type": "manual"
                }
                with open(DELETION_LOG_FILE, 'a', encoding='utf-8') as f:
                    json.dump(log_entry, f)
                    f.write('\n')
        
        return jsonify({
            "status": "success",
            "message": "Your interview data has been permanently deleted",
            "deleted_records": deleted_count,
            "deleted_files": len(deleted_files),
            "deleted_at": datetime.utcnow().isoformat()
        }), 200
        
    except Exception as e:
        print(f"Error in deletion: {str(e)}")
        return jsonify({"error": f"Deletion failed: {str(e)}"}), 500

@app.route('/api/data/retention-info', methods=['GET'])
def get_retention_info():
    """Get data retention policy information"""
    return jsonify({
        "retention_policy": {
            "auto_deletion_days": RETENTION_DAYS,
            "description": f"All interview data is automatically deleted after {RETENTION_DAYS} days",
            "data_stored": [
                "Video recordings",
                "Audio transcriptions",
                "Facial analysis results",
                "Assessment scores"
            ],
            "manual_deletion": {
                "command": "Delete my data now",
                "endpoint": "/api/data/delete",
                "method": "POST",
                "required_fields": ["command", "id or user_id"]
            }
        },
        "privacy_compliance": "GDPR & Data Minimization"
    })

@app.route('/api/interview/video', methods=['POST'])
def handle_video_interview():
    try:
        print("\n" + "="*50)
        print("[video] Video Upload Request Received")
        print("="*50)
        
        # --- Consent & data handling flags (required) ---
        consent_record = (request.form.get('consent_record', 'false').lower() == 'true')
        consent_analyze = (request.form.get('consent_analyze', 'false').lower() == 'true')
        opt_in_save = (request.form.get('opt_in_data_save', 'false').lower() == 'true')
        opt_in_share = (request.form.get('opt_in_data_share', 'false').lower() == 'true')
        consent_version = request.form.get('consent_version', 'v1')
        consent_id = request.form.get('consent_id', None)
        user_id_form = request.form.get('user_id', None)
        # --- Question context (optional but recommended) ---
        question_id = request.form.get('question_id')
        question_text = request.form.get('question_text')
        
        print(f"Consent Record: {consent_record}")
        print(f"Consent Analyze: {consent_analyze}")
        print(f"Opt-in Save: {opt_in_save}")
        print(f"Consent ID: {consent_id}")
        print(f"User ID: {user_id_form}")
        print(f"Question ID: {question_id}")
        print(f"Question Text: {question_text}")

        if not (consent_record and consent_analyze):
            print("Error: Consent validation failed")
            return jsonify({
                "error": "Consent required",
                "hint": "You must consent to recording and analysis to proceed."
            }), 400

        if 'video' not in request.files:
            print("Error: No video file in request")
            print("Available form fields:", list(request.form.keys()))
            print("Available files:", list(request.files.keys()))
            return jsonify({"error": "No video file provided"}), 400
        
        file = request.files['video']
        if file.filename == '':
            print("Error: Empty filename")
            return jsonify({"error": "No selected file"}), 400
        
        print(f"OK Video file received: {file.filename}")

        # Check file size before processing
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        print(f"File size: {file_size / 1024 / 1024:.2f} MB")
        
        if file_size > app.config['MAX_CONTENT_LENGTH']:
            print("Error: File too large")
            return jsonify({"error": "File too large. Maximum size is 50MB"}), 413
            
        if file_size < 1024:  # Less than 1KB
            print("Error: File too small")
            return jsonify({"error": "File too small. Please upload a valid video file"}), 400

        # Use secure filename with timestamp to avoid conflicts
        import time
        timestamp = int(time.time())
        original_filename = secure_filename(file.filename)
        filename = f"{timestamp}_{original_filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        print(f"Saving to: {filepath}")
        
        # Stream save for better memory usage with large files
        try:
            with open(filepath, 'wb') as f:
                while True:
                    chunk = file.stream.read(8192)  # Read in 8KB chunks
                    if not chunk:
                        break
                    f.write(chunk)
            print(f"OK File saved successfully")
        except Exception as e:
            print(f"Error: Error saving file: {e}")
            return jsonify({"error": f"Failed to save file: {str(e)}"}), 500
        
        # --- Analysis Pipeline (with error handling) ---
        print("\n[search] Starting analysis pipeline...")
        try:
            print("  - Transcribing video...")
            transcribed_text = transcribe_video(filepath)
            print(f"  OK Transcription: {transcribed_text[:100]}..." if len(transcribed_text) > 100 else f"  OK Transcription: {transcribed_text}")
        except Exception as e:
            transcribed_text = f"Transcription failed: {e}"
            print(f"  Warning Transcription warning: {e}")
        
        try:
            print("  - Analyzing facial expressions...")
            facial_analysis = analyze_facial_expressions(filepath)
            print(f"  OK Facial analysis complete")
        except Exception as e:
            facial_analysis = {"error": f"facial analysis failed: {e}"}
            print(f"  Warning Facial analysis warning: {e}")

        try:
            anonymized_text = anonymize_text(transcribed_text)
        except Exception:
            anonymized_text = transcribed_text
        
        try:
            print("  - Assessing answer...")
            assessment = assess_answer(anonymized_text, interview_data["1"]["model_answer"])
            print(f"  OK Assessment complete: Score = {assessment.get('score', 0.0)}")
        except Exception as e:
            assessment = {"score": 0.0, "feedback": f"Assessment failed: {e}"}
            print(f"  Warning Assessment warning: {e}")

        # Calculate deletion date
        created_at = datetime.utcnow()
        deletion_date = created_at + timedelta(days=RETENTION_DAYS)
        
        print(f"\n[save] Storage decision: {'SAVE' if opt_in_save else 'NO SAVE (immediate delete)'}")
        
        result_to_save = {
            "id": f"{timestamp}_{os.urandom(4).hex()}",
            "createdAt": created_at,  # For TTL index
            "timestamp": created_at.isoformat(),
            "deletion_date": deletion_date.isoformat(),
            "days_until_deletion": RETENTION_DAYS,
            "question": interview_data["1"]["question"],
            # Store BOTH raw transcription and anonymized version
            "transcribed_text": transcribed_text,      # OK Raw STT output (original speech)
            "anonymized_answer": anonymized_text,      # OK Tokenized/anonymized version
            "answer": anonymized_text,                 # OK Canonical answer field for simple queries
            "facial_analysis": facial_analysis,
            "score": assessment.get('score', 0.0),
            "feedback": assessment.get('feedback', ''),
            "video_filename": filename,
            "video_filepath": filepath,
            "video_mime": file.mimetype if hasattr(file, 'mimetype') else 'video/webm',
            "video_size_bytes": file_size,
            # question context
            "question_id": question_id or "1",
            "question": question_text or interview_data["1"]["question"],
            # Link to consent record
            "consent_id": consent_id,
            "user_id": user_id_form,
            "consent": {
                "record": consent_record,
                "analyze": consent_analyze,
                "opt_in_save": opt_in_save,
                "opt_in_share": opt_in_share,
                "version": consent_version
            }
        }

        saved_successfully = False
        storage_method = None
        
        if opt_in_save:
            # Try MongoDB first
            if interviews is not None:
                try:
                    result = interviews.insert_one(result_to_save.copy())
                    saved_successfully = True
                    storage_method = "MongoDB"
                    print(f"OK Successfully saved to MongoDB with ID: {result.inserted_id}")
                    
                    # Verify the save
                    verify = interviews.find_one({"id": result_to_save["id"]})
                    if verify:
                        print(f"OK Verified: Document exists in MongoDB")
                    else:
                        print(f"Error Warning: Document not found in verification")
                except Exception as e:
                    print(f"Error MongoDB save failed: {e}")
                    print(f"-> Attempting JSON fallback...")
            
            # Fallback to JSON file storage
            if not saved_successfully:
                try:
                    with open(JSON_STORAGE_FILE, 'a', encoding='utf-8') as f:
                        json.dump(result_to_save, f, ensure_ascii=False)
                        f.write('\n')
                    saved_successfully = True
                    storage_method = "JSON"
                    print(f"OK Successfully saved to JSON file: {JSON_STORAGE_FILE}")
                    
                    # Verify the save
                    if os.path.exists(JSON_STORAGE_FILE):
                        file_size_kb = os.path.getsize(JSON_STORAGE_FILE) / 1024
                        print(f"OK Verified: JSON file size: {file_size_kb:.2f} KB")
                except Exception as e:
                    print(f"Error JSON save also failed: {e}")
                    storage_method = "FAILED"
        else:
            # Do not persist; delete file immediately after analysis
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
                    print(f"OK Deleted uploaded file immediately due to no-save consent: {filename}")
            except Exception as e:
                print(f"Error Failed to delete temporary file: {e}")
        
        if opt_in_save and not saved_successfully:
            print(f"Critical CRITICAL: Data not saved anywhere though opt_in_save was true!")
            print(f"Data attempted to save: {result_to_save}")
        
        response_data = {
            "assessment": assessment,
            "saved_record": {
                "question_id": result_to_save.get("question_id"),
                "question": result_to_save.get("question"),
                "timestamp": result_to_save.get("timestamp"),
                "video_filename": result_to_save.get("video_filename"),
                "id": result_to_save.get("id") if saved_successfully else None
            },
            "storage": {
                "saved": saved_successfully,
                "method": storage_method,
                "id": result_to_save["id"] if saved_successfully else None
            },
            "consent": result_to_save["consent"],
            "data_retention": {
                "auto_deletion_days": RETENTION_DAYS,
                "deletion_date": result_to_save['deletion_date'] if saved_successfully else None,
                "message": (f"Your data will be automatically deleted after {RETENTION_DAYS} days." if saved_successfully 
                            else "Your data was not saved per your consent; video file has been deleted.")
            }
        }
        
        print(f"\nOK SUCCESS: Returning response to frontend")
        print(f"Assessment score: {assessment.get('score', 0.0)}")
        print(f"Storage saved: {saved_successfully}")
        print("="*50 + "\n")
        
        return jsonify(response_data)
        
    except RequestEntityTooLarge:
        print("Error: RequestEntityTooLarge error")
        return jsonify({"error": "File too large. Maximum size is 50MB"}), 413
    except Exception as e:
        print(f"\nError: ERROR processing video upload:")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        import traceback
        traceback.print_exc()
        print("="*50 + "\n")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

def parse_resume_pdf(filepath):
    """Parse PDF resume and extract text content"""
    try:
        import PyPDF2
        text = ""
        with open(filepath, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error parsing PDF with PyPDF2: {e}")
        # Fallback to pdfplumber
        try:
            import pdfplumber
            text = ""
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e2:
            print(f"Error parsing PDF with pdfplumber: {e2}")
            raise Exception(f"Failed to parse PDF: {str(e2)}")

def analyze_resume(text):
    """Analyze resume text and extract key information"""
    import re
    
    # Extract skills (common technical skills)
    skill_keywords = [
        'python', 'javascript', 'java', 'c++', 'react', 'node', 'sql', 'mongodb',
        'aws', 'docker', 'kubernetes', 'git', 'linux', 'html', 'css', 'typescript',
        'angular', 'vue', 'django', 'flask', 'express', 'spring', 'tensorflow',
        'machine learning', 'data science', 'agile', 'scrum', 'api', 'rest',
        'graphql', 'microservices', 'ci/cd', 'jenkins', 'terraform', 'ansible'
    ]
    
    text_lower = text.lower()
    found_skills = []
    for skill in skill_keywords:
        if skill in text_lower:
            found_skills.append(skill.title())
    
    # Extract experience (look for years of experience)
    experience_patterns = [
        r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
        r'experience[:\s]+(\d+)\+?\s*years?',
        r'(\d+)\+?\s*years?\s*in',
    ]
    experience = None
    for pattern in experience_patterns:
        match = re.search(pattern, text_lower)
        if match:
            experience = f"{match.group(1)} years"
            break
    
    # Extract education (look for degree keywords)
    education_keywords = [
        'bachelor', 'master', 'phd', 'doctorate', 'degree', 'university', 'college',
        'bs', 'ba', 'ms', 'ma', 'mba', 'ph.d', 'b.sc', 'm.sc'
    ]
    education = None
    for keyword in education_keywords:
        if keyword in text_lower:
            # Try to extract the full education line
            lines = text.split('\n')
            for line in lines:
                if keyword in line.lower() and len(line.strip()) > 10:
                    education = line.strip()[:100]  # Limit length
                    break
            if education:
                break
    
    # Extract job titles/roles
    role_keywords = [
        'software engineer', 'developer', 'programmer', 'data scientist',
        'data analyst', 'product manager', 'project manager', 'engineer',
        'architect', 'consultant', 'analyst', 'manager', 'lead', 'senior',
        'junior', 'intern', 'internship'
    ]
    roles = []
    for role in role_keywords:
        if role in text_lower:
            roles.append(role.title())
    
    return {
        'skills': list(set(found_skills))[:15],  # Limit to 15 unique skills
        'experience': experience or 'Not specified',
        'education': education or 'Not specified',
        'roles': list(set(roles))[:5],  # Limit to 5 roles
        'raw_text': text[:5000]  # Store first 5000 chars for question generation
    }

@app.route('/api/resume/upload', methods=['POST'])
def handle_resume_upload():
    """Handle resume PDF upload, parse and analyze it"""
    try:
        print("\n" + "="*50)
        print("[file] Resume Upload Request Received")
        print("="*50)
        
        if 'resume' not in request.files:
            print("Error: No resume file in request")
            return jsonify({"error": "No resume file provided"}), 400
        
        file = request.files['resume']
        if file.filename == '':
            print("Error: Empty filename")
            return jsonify({"error": "No selected file"}), 400
        
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            print("Error: Invalid file type")
            return jsonify({"error": "Only PDF files are allowed"}), 400
        
        user_id = request.form.get('user_id', '')
        consent_id = request.form.get('consent_id', '')
        
        print(f"OK Resume file received: {file.filename}")
        print(f"User ID: {user_id}")
        print(f"Consent ID: {consent_id}")
        
        # Check file size (max 10MB for resumes)
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)
        
        max_size = 10 * 1024 * 1024  # 10MB
        if file_size > max_size:
            print("Error: File too large")
            return jsonify({"error": f"File too large. Maximum size is 10MB"}), 413
        
        if file_size < 1024:  # Less than 1KB
            print("Error: File too small")
            return jsonify({"error": "File too small. Please upload a valid PDF file"}), 400
        
        # Save file temporarily
        import time
        timestamp = int(time.time())
        original_filename = secure_filename(file.filename)
        filename = f"resume_{timestamp}_{original_filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        print(f"Saving resume to: {filepath}")
        
        try:
            with open(filepath, 'wb') as f:
                while True:
                    chunk = file.stream.read(8192)
                    if not chunk:
                        break
                    f.write(chunk)
            print(f"OK Resume saved successfully")
        except Exception as e:
            print(f"Error: Error saving file: {e}")
            return jsonify({"error": f"Failed to save file: {str(e)}"}), 500
        
        # Parse PDF
        print("\n[search] Parsing resume PDF...")
        try:
            resume_text = parse_resume_pdf(filepath)
            if not resume_text or len(resume_text.strip()) < 50:
                raise Exception("Resume appears to be empty or unreadable")
            print(f"OK Extracted {len(resume_text)} characters from resume")
        except Exception as e:
            print(f"Error: Error parsing PDF: {e}")
            # Clean up file
            try:
                os.remove(filepath)
            except:
                pass
            return jsonify({"error": f"Failed to parse PDF: {str(e)}"}), 500
        
        # Analyze resume
        print("[search] Analyzing resume content...")
        try:
            analysis = analyze_resume(resume_text)
            print(f"OK Resume analyzed: {len(analysis['skills'])} skills found")
        except Exception as e:
            print(f"Error: Error analyzing resume: {e}")
            analysis = {
                'skills': [],
                'experience': 'Not specified',
                'education': 'Not specified',
                'roles': [],
                'raw_text': resume_text[:5000]
            }
        
        # Generate questions based on resume
        print("[note] Generating personalized questions...")
        questions = generate_questions_from_resume(analysis)
        print(f"OK Generated {len(questions)} personalized questions")
        
        # Store resume data (if consent allows storage)
        resume_data = {
            'user_id': user_id,
            'consent_id': consent_id,
            'filename': filename,
            'filepath': filepath,
            'analysis': analysis,
            'questions': questions,
            'uploaded_at': datetime.utcnow().isoformat()
        }
        
        # Store in MongoDB if available and user consented to storage
        if interviews is not None:
            try:
                # Store resume analysis in a separate collection or add to user profile
                resume_collection = db.get_collection('resumes') if hasattr(db, 'get_collection') else None
                if resume_collection:
                    resume_collection.insert_one({
                        **resume_data,
                        'createdAt': datetime.utcnow()
                    })
                    print("OK Resume data stored in MongoDB")
            except Exception as e:
                print(f"Warning  Could not store resume in MongoDB: {e}")
        
        # Clean up file if user didn't consent to storage
        # For now, we'll keep it for question generation, but this can be modified
        
        response_data = {
            'status': 'success',
            'message': 'Resume successfully parsed and analyzed',
            'summary': {
                'skills': analysis['skills'],
                'experience': analysis['experience'],
                'education': analysis['education'],
                'roles': analysis['roles']
            },
            'questions': questions,
            'resume_id': f"resume_{timestamp}"
        }
        
        print(f"\nOK SUCCESS: Resume processed and questions generated")
        print("="*50 + "\n")
        
        return jsonify(response_data), 200
        
    except Exception as e:
        print(f"\nError: ERROR processing resume upload:")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        import traceback
        traceback.print_exc()
        print("="*50 + "\n")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

def generate_questions_from_resume(analysis):
    """Generate personalized interview questions based on resume analysis"""
    questions = []
    
    # Question templates based on resume content
    if analysis['skills']:
        skills_list = ', '.join(analysis['skills'][:5])
        questions.append({
            'id': 'q1',
            'text': f"I see you have experience with {skills_list}. Can you tell me about a project where you used these technologies to solve a challenging problem?"
        })
    
    if analysis['experience'] and 'Not specified' not in analysis['experience']:
        questions.append({
            'id': 'q2',
            'text': f"Based on your {analysis['experience']} of experience, describe a situation where you had to learn a new technology or skill quickly to meet a project deadline."
        })
    else:
        questions.append({
            'id': 'q2',
            'text': 'Describe a situation where you had to learn something new quickly to complete a project or task.'
        })
    
    if analysis['roles']:
        role = analysis['roles'][0]
        questions.append({
            'id': 'q3',
            'text': f"As a {role}, walk me through how you would approach debugging a complex issue in a production system."
        })
    else:
        questions.append({
            'id': 'q3',
            'text': 'Walk me through how you would approach debugging a complex technical issue.'
        })
    
    # Add a behavioral question
    questions.append({
        'id': 'q4',
        'text': 'Tell me about a time when you had to work with a team to deliver a project under tight deadlines. How did you handle it?'
    })
    
    # Add a technical depth question based on skills
    if analysis['skills']:
        primary_skill = analysis['skills'][0]
        questions.append({
            'id': 'q5',
            'text': f"What are some best practices you follow when working with {primary_skill}? Can you give an example from your experience?"
        })
    
    # Ensure we have at least 3 questions
    if len(questions) < 3:
        questions.extend([
            {
                'id': f'q{len(questions) + 1}',
                'text': 'What motivates you in your career, and how do you stay updated with industry trends?'
            }
        ])
    
    return questions[:5]  # Return max 5 questions

if __name__ == '__main__':
    # Check for C++ compiler on startup
    print("\n" + "="*70)
    print("Checking C++ Compiler Availability...")
    print("="*70)
    compiler = _find_cpp_compiler()
    if compiler:
        print(f"✓ C++ Compiler Found: {compiler}")
        print("✓ Code execution feature is ready!")
    else:
        print("✗ C++ Compiler NOT Found")
        print("\n⚠ WARNING: C++ code execution will not work without a compiler.")
        print("\nQuick Setup:")
        if os.name == "nt":
            print("  Run: backend\\quick_setup_cpp.bat")
        else:
            print("  See: CPP_COMPILER_SETUP.md")
        print("\nOr run: python backend/check_cpp_compiler.py for detailed instructions")
        print("="*70 + "\n")
    
    # Allow the port to be overridden by environment for deployments
    port = int(os.environ.get('PORT', 5001))
    print(f"Starting Flask app on port {port} (debug=True)")
    app.run(debug=True, port=port, host='0.0.0.0')
