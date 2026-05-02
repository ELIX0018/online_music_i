from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

songs = [
    {
        "song": "夜曲",
        "alias": "十一月的萧邦",
        "sing": "周杰伦",
        "pic": "https://picsum.photos/seed/song1/200/200",
        "id": 1,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
    },
    {
        "song": "晴天",
        "alias": "叶惠美",
        "sing": "周杰伦",
        "pic": "https://picsum.photos/seed/song2/200/200",
        "id": 2,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3"
    },
    {
        "song": "七里香",
        "alias": "七里香",
        "sing": "周杰伦",
        "pic": "https://picsum.photos/seed/song3/200/200",
        "id": 3,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3"
    },
    {
        "song": "青花瓷",
        "alias": "我很忙",
        "sing": "周杰伦",
        "pic": "https://picsum.photos/seed/song4/200/200",
        "id": 4,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3"
    },
    {
        "song": "稻香",
        "alias": "魔杰座",
        "sing": "周杰伦",
        "pic": "https://picsum.photos/seed/song5/200/200",
        "id": 5,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3"
    },
    {
        "song": "告白气球",
        "alias": "周杰伦的床边故事",
        "sing": "周杰伦",
        "pic": "https://picsum.photos/seed/song6/200/200",
        "id": 6,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3"
    },
    {
        "song": "起风了",
        "alias": "起风了",
        "sing": "买辣椒也用券",
        "pic": "https://picsum.photos/seed/song7/200/200",
        "id": 7,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3"
    },
    {
        "song": "平凡之路",
        "alias": "平凡之路",
        "sing": "朴树",
        "pic": "https://picsum.photos/seed/song8/200/200",
        "id": 8,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3"
    },
    {
        "song": "光辉岁月",
        "alias": "命运派对",
        "sing": "Beyond",
        "pic": "https://picsum.photos/seed/song9/200/200",
        "id": 9,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-9.mp3"
    },
    {
        "song": "海阔天空",
        "alias": "乐与怒",
        "sing": "Beyond",
        "pic": "https://picsum.photos/seed/song10/200/200",
        "id": 10,
        "url": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-10.mp3"
    }
]

@app.route('/songs', methods=['GET'])
def get_songs():
    return jsonify({
        "code": 200,
        "msg": "成功",
        "data": songs
    })

@app.route('/songs/<int:song_id>', methods=['GET'])
def get_song(song_id):
    song = next((s for s in songs if s['id'] == song_id), None)
    if song:
        return jsonify({
            "code": 200,
            "msg": "成功",
            "data": song
        })
    return jsonify({"code": 404, "msg": "歌曲不存在"}), 404

@app.route('/search', methods=['GET'])
def search_songs():
    keyword = request.args.get('keyword', '').lower()
    if not keyword:
        return jsonify({
            "code": 200,
            "msg": "成功",
            "data": songs
        })
    
    filtered = [s for s in songs if 
               keyword in s['song'].lower() or 
               keyword in s['sing'].lower() or 
               keyword in s['alias'].lower()]
    
    return jsonify({
        "code": 200,
        "msg": "成功",
        "data": filtered
    })

if __name__ == '__main__':
    print("=" * 60)
    print("示例音乐API服务器")
    print("=" * 60)
    print("API地址: http://localhost:8080/songs")
    print("搜索API: http://localhost:8080/search?keyword=关键词")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=8080)
