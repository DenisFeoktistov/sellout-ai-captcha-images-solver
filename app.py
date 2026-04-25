import time

from flask import Flask, request, jsonify, send_file
from PIL import Image


from main import solution, overlay_images

app = Flask(__name__)


@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})


@app.route('/test', methods=['POST'])
def test():
    return "1"


@app.route('/process_captcha', methods=['POST'])
def process_captcha():
    if 'captcha_large' not in request.files or 'captcha_small' not in request.files:
        return jsonify({'error': 'Both captcha_small and captcha_large must be provided.'}), 400

    large_captcha_name = "captcha_large.png"
    small_captcha_name = "captcha_small.png"
    request.files['captcha_small'].save(small_captcha_name)
    request.files['captcha_large'].save(large_captcha_name)

    start_time = time.time()

    float_value = solution(small_captcha_name, large_captcha_name)

    end_time = time.time()
    elapsed_time = end_time - start_time

    # Return the float value as a JSON response
    return jsonify({'result': float_value, 'time': elapsed_time})


@app.route('/get_image', methods=['POST'])
def get_image():
    if 'captcha_large' not in request.files or 'captcha_small' not in request.files:
        return jsonify({'error': 'Both captcha_small and captcha_large must be provided.'}), 400

    large_captcha_name = "captcha_large.png"
    small_captcha_name = "captcha_small.png"
    request.files['captcha_small'].save(small_captcha_name)
    request.files['captcha_large'].save(large_captcha_name)

    float_value = solution(small_captcha_name, large_captcha_name)

    overlay_images(large_captcha_name, small_captcha_name, float_value, result_name="overlay.png")

    return send_file('overlay.png', mimetype='image/png')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
