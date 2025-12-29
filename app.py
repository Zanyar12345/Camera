"""
from flask import Flask, render_template, abort

app = Flask(__name__)

@app.route('/map')
def index():
    return render_template('index.html')


# only allow camera1–camera4, but you can extend this list
VALID_CAMERAS = {'camera1', 'camera2', 'camera3', 'camera4', "camera5", "zero1", "zero2"}

@app.route('/<camera_id>')
def camera_view(camera_id):
    if camera_id not in VALID_CAMERAS:
        abort(404)
    return render_template('cameras.html', camera_id=camera_id)


ROSBRIDGE_URL = "ws://127.0.0.1:9090"
IMAGE_TOPIC   = "/zed/zed_node/rgb/image_rect_color/compressed"  # or "/webcam_image" for raw
MSG_TYPE      = "sensor_msgs/msg/CompressedImage"  # "sensor_msgs/Image" if raw


@app.route("/zed")
def zed():
    return render_template("zed.html",
                           rosbridge_url=ROSBRIDGE_URL,
                           image_topic=IMAGE_TOPIC,
                           msg_type=MSG_TYPE)

if __name__ == '__main__':
    # listen on 127.0.0.1:8000
    app.run(host='127.0.0.1', port=8000, debug=True)
"""






from flask import Flask, render_template, abort, request, jsonify
import os, base64
from datetime import datetime

app = Flask(__name__)

SAVE_DIR = os.path.join(app.root_path, "snapshots")
os.makedirs(SAVE_DIR, exist_ok=True)

@app.route('/map')
def index():
    return render_template('index.html')

VALID_CAMERAS = {'camera1', 'camera2', 'camera3', 'camera4', "camera5", "zero1", "zero2"}

@app.route('/<camera_id>')
def camera_view(camera_id):
    if camera_id not in VALID_CAMERAS:
        abort(404)
    return render_template('cameras.html', camera_id=camera_id)

@app.route("/save_snapshot", methods=["POST"])
def save_snapshot():
    data = request.get_json(force=True)

    if "image" not in data:
        return jsonify(ok=False, error="no image"), 400

    image_b64 = data["image"].split(",", 1)[1]
    camera_id = data.get("camera_id", "camera")

    filename = f"{camera_id}_{datetime.now().strftime('%Y_%m_%d_%H_%M_%S')}.png"
    path = os.path.join(SAVE_DIR, filename)

    with open(path, "wb") as f:
        f.write(base64.b64decode(image_b64))

    print("Snapshot kaydedildi:", path)
    return jsonify(ok=True, file=filename)
 

ROSBRIDGE_URL = "ws://127.0.0.1:9090"
IMAGE_TOPIC   = "/zed/zed_node/rgb/image_rect_color/compressed"
MSG_TYPE      = "sensor_msgs/msg/CompressedImage"

@app.route("/zed")
def zed():
    return render_template(
        "zed.html",
        rosbridge_url=ROSBRIDGE_URL,
        image_topic=IMAGE_TOPIC,
        msg_type=MSG_TYPE
    )

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=True)
