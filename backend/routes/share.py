import io
import base64
import qrcode
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

share = Blueprint('share', __name__)

@share.route('/share/qrcode', methods=['POST'])
@login_required
def generate_qrcode():
    data = request.get_json()
    
    if not data or not data.get('url'):
        return jsonify({'code': 400, 'msg': '请提供要生成二维码的URL'}), 400
    
    try:
        url = data.get('url')
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color='black', back_color='white')
        
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        data_url = f'data:image/png;base64,{img_base64}'
        
        return jsonify({
            'code': 200,
            'msg': 'success',
            'data': {
                'qrcode': data_url,
                'url': url
            }
        })
        
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'生成二维码失败: {str(e)}'}), 500
