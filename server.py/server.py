from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp
import os
import glob

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)


def clean_downloads():
    files = glob.glob(f"{DOWNLOAD_FOLDER}/*")
    for f in files:
        try:
            os.remove(f)
        except:
            pass


@app.route("/")
def index():
    return app.send_static_file("index.html")


@app.route("/info", methods=["POST"])
def get_info():
    data = request.json
    url = data.get("url", "")
    if not url:
        return jsonify({"error": "URL nahi mili"}), 400
    try:
        opts = {"quiet": True, "no_warnings": True}
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
        return jsonify({
            "title": info.get("title", "Unknown"),
            "duration": info.get("duration", 0),
            "thumbnail": info.get("thumbnail", ""),
            "platform": info.get("extractor_key", "Unknown"),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/download", methods=["POST"])
def download():
    data = request.json
    url = data.get("url", "")
    quality = data.get("quality", "720p")
    if not url:
        return jsonify({"error": "URL nahi mili"}), 400

    clean_downloads()

    try:
        if quality == "mp3":
            opts = {
                "format": "bestaudio/best",
                "outtmpl": f"{DOWNLOAD_FOLDER}/%(title)s.%(ext)s",
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }],
                "quiet": True,
            }
        else:
            height = quality.replace("p", "")
            opts = {
                "format": f"bestvideo[height<={height}]+bestaudio/best/best[height<={height}]",
                "outtmpl": f"{DOWNLOAD_FOLDER}/%(title)s.%(ext)s",
                "merge_output_format": "mp4",
                "quiet": True,
            }

        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        if quality == "mp3":
            filename = os.path.splitext(filename)[0] + ".mp3"

        if not os.path.exists(filename):
            files = glob.glob(f"{DOWNLOAD_FOLDER}/*")
            if files:
                filename = files[0]

        return send_file(
            filename,
            as_attachment=True,
            download_name=os.path.basename(filename)
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("=" * 40)
    print("  Video Downloader Server Chalu Hai!")
    print(f"  Port: {port}")
    print("=" * 40)
    app.run(host="0.0.0.0", port=port, debug=False)
