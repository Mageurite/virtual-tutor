from flask import Blueprint, request, jsonify, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
import httpx
from models.user import User
from services.http_client import http_client
import os
import json

# Blueprint for avatar-related routes
avatar_bp = Blueprint("avatar", __name__)


@avatar_bp.route("/webrtc/<path:path>", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
def webrtc_proxy(path):
    """Proxy WebRTC requests to port 8615 (bypass port mapping issue)"""
    webrtc_url = f"http://localhost:8615/{path}"
    
    try:
        # Prepare headers
        headers = {k: v for k, v in request.headers if k.lower() not in ['host', 'content-length']}
        
        # Forward request using connection pool
        if request.method == "POST":
            resp = http_client.post(
                webrtc_url, 
                headers=headers, 
                content=request.get_data(),
                timeout=30.0
            )
        elif request.method == "GET":
            resp = http_client.get(
                webrtc_url, 
                headers=headers, 
                params=request.args,
                timeout=30.0
            )
        else:
            resp = http_client.request(
                request.method, 
                webrtc_url, 
                headers=headers, 
                content=request.get_data(),
                timeout=30.0
            )
        
        # Return response
        return Response(resp.content, status=resp.status_code, headers=dict(resp.headers))
    except httpx.TimeoutException:
        return jsonify(msg="Proxy timeout"), 504
    except httpx.RequestError as e:
        return jsonify(msg=f"Proxy error: {str(e)}"), 502
    except Exception as e:
        return jsonify(msg=f"Unexpected error: {str(e)}"), 502


@avatar_bp.route("/avatar/list", methods=["GET"])
@jwt_required()
def fetch_avatars():
    """Fetch list of available avatars from the avatar service."""
    current_user_email = get_jwt_identity()
    user = User.query.filter_by(email=current_user_email).first()

    try:
        response = http_client.get(
            "http://localhost:8606/avatar/get_avatars", 
            timeout=10.0
        )
        data = response.json()
        
        # 前端期望对象格式：{avatar_name: {clone: bool, description: str, ...}}
        if data.get('status') == 'success' and 'avatars' in data:
            avatars = data['avatars']
            # 如果avatars已经是字典格式（新版API），直接使用
            if isinstance(avatars, dict):
                # 添加clone字段（基于support_clone）
                for avatar_name, config in avatars.items():
                    config['clone'] = config.get('support_clone', False)
                return jsonify(avatars), 200
            # 如果avatars是列表格式（旧版API），转换为对象格式
            elif isinstance(avatars, list):
                avatar_dict = {}
                for avatar_name in avatars:
                    avatar_dict[avatar_name] = {
                        "clone": False,
                        "description": f"Avatar: {avatar_name}",
                        "status": "active",
                        "timbre": "",
                        "tts_model": "",
                        "avatar_model": ""
                    }
                return jsonify(avatar_dict), 200
        return jsonify(data), response.status_code
    except httpx.TimeoutException:
        return jsonify(msg="Avatar service timeout"), 504
    except httpx.RequestError as e:
        return jsonify(msg="Failed to connect to avatar service", error=str(e)), 500
    except Exception as e:
        return jsonify(msg="Unexpected error", error=str(e)), 500


@avatar_bp.route("/avatar/preview", methods=["POST"])
@jwt_required()
def forward_avatar_preview():
    """Request an avatar preview from the avatar service and return the image."""
    current_user_email = get_jwt_identity()
    user = User.query.filter_by(email=current_user_email).first()

    avatar_name = request.form.get("avatar_name")
    if not avatar_name:
        return jsonify(msg="Missing avatar_name in form-data"), 400

    try:
        response = http_client.post(
            "http://localhost:8606/avatar/preview",
            data={"avatar_name": avatar_name},
            timeout=10.0
        )

        if response.status_code != 200:
            return jsonify(msg="Failed to get avatar preview", detail=response.text), response.status_code

        # Forward image content directly to the client
        return Response(
            response.content,
            status=response.status_code,
            content_type=response.headers.get("Content-Type", "image/png")
        )

    except httpx.TimeoutException:
        return jsonify(msg="Avatar service timeout"), 504
    except httpx.RequestError as e:
        return jsonify(msg="Error forwarding to avatar service", error=str(e)), 500
    except Exception as e:
        return jsonify(msg="Unexpected error", error=str(e)), 500


@avatar_bp.route("/avatar/add", methods=["POST"])
@jwt_required()
def add_avatar():
    """Forward avatar creation request to the avatar service (tutor only)."""
    admin_email = get_jwt_identity()
    admin = User.query.filter_by(email=admin_email).first()

    if not admin or admin.role.lower() != "tutor":
        return jsonify({"msg": "Permission denied"}), 403

    # Collect form fields
    form_fields = [
        "name", "avatar_blur", "support_clone", "timbre",
        "tts_model", "avatar_model", "description"
    ]
    data = {field: request.form.get(field) for field in form_fields if field in request.form}

    prompt_face = request.files.get("prompt_face")
    prompt_voice = request.files.get("prompt_voice")

    files = {}
    if prompt_face:
        files["prompt_face"] = (prompt_face.filename, prompt_face.stream.read(), prompt_face.mimetype)
    if prompt_voice:
        files["prompt_voice"] = (prompt_voice.filename, prompt_voice.stream.read(), prompt_voice.mimetype)

    try:
        response = http_client.post(
            "http://localhost:8606/avatar/add",
            data=data,
            files=files,
            timeout=900.0  # 15分钟超时，创建avatar需要较长时间
        )

        try:
            response_data = response.json()
        except ValueError:
            return jsonify(msg="Invalid JSON response from avatar service", raw=response.text), 500

        if response_data.get("status") == "success":
            return jsonify(response_data), 200
        else:
            return jsonify(msg="Avatar creation failed", detail=response_data), 400

    except httpx.TimeoutException:
        return jsonify(msg="Avatar creation timeout (exceeded 15 minutes)"), 504
    except httpx.RequestError as e:
        return jsonify(msg="Error forwarding to avatar service", error=str(e)), 500
    except Exception as e:
        return jsonify(msg="Unexpected error", error=str(e)), 500


@avatar_bp.route("/tts/models", methods=["GET"])
@jwt_required()
def get_tts_models():
    """Fetch available TTS models from the model_info.json file."""
    current_user_email = get_jwt_identity()
    try:
        # 直接从model_info.json文件读取TTS模型列表
        # 获取model_info.json文件路径
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        model_info_file = os.path.join(project_root, "tts", "model_info.json")
        
        if not os.path.exists(model_info_file):
            return jsonify(msg="Model information file not found"), 404
        
        # 读取模型信息
        with open(model_info_file, 'r', encoding='utf-8') as f:
            contents = json.load(f)
        
        # 构造返回数据格式
        model_info = {}
        for model_name, info in contents.items():
            clone = info.get("clone", False)
            if clone:
                timbres = None
                cur_timbre = None
            else:
                timbres = info.get("timbres", [])
                cur_timbre = info.get("cur_timbre", None)
            
            model_info[model_name] = {
                "full_name": info.get("full_name", ""),
                "clone": clone,
                "status": info.get("status", "unknown"),
                "license": info.get("license", "unknown"),
                "timbres": timbres,
                "cur_timbre": cur_timbre
            }
        
        return jsonify(model_info), 200

    except Exception as e:
        return jsonify(msg="Error reading TTS models", error=str(e)), 500


@avatar_bp.route("/avatar/delete", methods=["POST"])
@jwt_required()
def forward_delete_avatar():
    """Forward avatar deletion request to the avatar service."""
    current_user_email = get_jwt_identity()

    avatar_name = request.form.get("name")
    if not avatar_name:
        return jsonify(msg="Missing 'name' in form-data"), 400

    try:
        response = http_client.post(
            "http://localhost:8606/avatar/delete",
            data={"name": avatar_name},
            timeout=10.0
        )

        try:
            response_data = response.json()
        except ValueError:
            return jsonify(msg="Invalid JSON response", raw=response.text), 500

        if response_data.get("status") == "success":
            return jsonify(response_data), 200
        else:
            return jsonify(msg="Avatar deletion failed", detail=response_data), 400

    except httpx.TimeoutException:
        return jsonify(msg="Avatar service timeout"), 504
    except httpx.RequestError as e:
        return jsonify(msg="Error forwarding to avatar service", error=str(e)), 500
    except Exception as e:
        return jsonify(msg="Unexpected error", error=str(e)), 500


@avatar_bp.route("/avatar/start", methods=["POST"])
@jwt_required()
def forward_start_avatar():
    """Forward avatar start request to the avatar service."""
    current_user_email = get_jwt_identity()

    avatar_name = request.form.get("avatar_name")
    if not avatar_name:
        return jsonify(msg="Missing 'avatar_name' in form-data"), 400

    try:
        response = http_client.post(
            "http://localhost:8606/avatar/start",
            data={"avatar_name": avatar_name},
            timeout=60.0
        )

        try:
            response_data = response.json()
        except ValueError:
            return jsonify(msg="Invalid JSON response from avatar service", raw=response.text), 500

        if response_data.get("status") == "success":
            return jsonify(response_data), 200
        else:
            return jsonify(msg="Avatar start failed", detail=response_data), 400

    except httpx.TimeoutException:
        return jsonify(msg="Avatar service timeout"), 504
    except httpx.RequestError as e:
        return jsonify(msg="Error forwarding to avatar service", error=str(e)), 500
    except Exception as e:
        return jsonify(msg="Unexpected error", error=str(e)), 500
