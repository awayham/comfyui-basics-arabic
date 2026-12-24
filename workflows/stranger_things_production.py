import json, urllib.request, time, os, sys

API = "http://127.0.0.1:8188"
LOG = "/teamspace/studios/this_studio/stranger_run.log"

STYLE = ("1980s Amblin adventure cinema, Stranger Things inspired, autumn 1983 small-town Indiana, "
         "anamorphic lens, teal shadows with warm amber and red neon accents, volumetric fog, "
         "fine film grain, VHS tape texture, soft lens flares")
NEG = ("low quality, worst quality, blurry, overexposed, flat lighting, static, deformed, extra limbs, "
       "bad anatomy, fused fingers, watermark, text, subtitles, logo, cartoon, anime, 3D render, ugly, "
       "jpeg artifacts, over-saturated, duplicate")

SHOTS = [
 dict(n=1, image="stranger_boy1.jpg", w=480, h=832, seed=19861106,
      prompt="Stranger Things style 1980s sci-fi adventure, autumn 1983 small town in Indiana, a brave 10 year old boy with dark curly hair wearing a striped sweater standing in a foggy pine forest clearing at night, mysterious blue and red neon light beams cutting through thick mist, floating glowing spores and dust particles, wet leaves, bicycle lamp glow far in the background, dark vines creeping at the edge of the frame, slow cinematic dolly in push toward the boy, he looks up with wonder, wind moves the leaves. " + STYLE),
 dict(n=2, image="stranger_garden_boy.jpg", w=448, h=832, seed=19861113,
      prompt="The boy in the striped sweater steps out into a moonlit pine forest clearing, he raises an old flashlight whose beam cuts through the mist, glowing spores drift upward around him, wind moves the leaves, camera slowly tilts up. " + STYLE),
 dict(n=3, image="stranger_two_kids.jpg", w=608, h=640, seed=19861120,
      prompt="Two brothers stand in front of a wooden school sign in a hazy 1983 schoolyard at dusk, the sign glows softly under a warm streetlamp, fog rolls across the ground, bicycles rest nearby, the boys look around curiously, camera slow push-in. " + STYLE),
 dict(n=4, image="stranger_friendbook.jpg", w=608, h=768, seed=19861127,
      prompt="The boy holds his school memory book in a dim school corridor, fluorescent lights flicker strangely, lockers along the wall, dust in the air, camera slow dolly forward, eerie but adventurous mood. " + STYLE),
 dict(n=5, image="stranger_trophy.jpg", w=512, h=768, seed=19861134,
      prompt="The boy in the striped sweater proudly lifts a golden trophy in a championship hall, the trophy catches a mysterious golden glow, silhouettes of a crowd in the background, dramatic rim lighting, slow orbit camera. " + STYLE),
 dict(n=6, image="stranger_father.jpg", w=576, h=768, seed=19861141,
      prompt="A father in a navy suit stands in a 1980s government laboratory office, CRT monitors blinking with data, papers on the desks, cold teal light with faint red emergency glow, he looks up from a file, camera slow pan. " + STYLE),
 dict(n=7, image="stranger_mother.jpg", w=512, h=768, seed=19861148,
      prompt="A mother in a cream headscarf stands in a warm 1980s family kitchen, Christmas string lights and an alphabet wall glowing softly behind her, she looks toward the window with a worried expression, warm amber light, slow dolly-in. " + STYLE),
 dict(n=8, image="stranger_two_kids.jpg", w=608, h=640, seed=19861155,
      prompt="The two brothers ride bicycles down a foggy forest road at night, their bike lamps cutting beams through the mist, glowing particles float in the air, camera tracking shot beside them, lens flares, wind in their hair. " + STYLE),
 dict(n=9, image="stranger_boy1.jpg", w=480, h=832, seed=19861162,
      prompt="The boy stands at the edge of a clearing staring up at a red storm sky, dark vines silhouetted against the clouds, floating spores swirl around him, wind in his hair, slow push-in. " + STYLE),
 dict(n=10, image="stranger_garden_boy.jpg", w=448, h=832, seed=19861169,
      prompt="The boy holds a walkie-talkie close to his face, a flashlight flickers in his other hand, the garden behind him darkens into thick fog, strange lights pulse in the distance, slow zoom in. " + STYLE),
 dict(n=11, image="stranger_mother.jpg", w=512, h=768, seed=19861176,
      prompt="The mother stands by the window holding a telephone, the Christmas lights behind her flicker, she looks outside into the night, camera slow pull back. " + STYLE),
 dict(n=12, image="stranger_father.jpg", w=576, h=768, seed=19861183,
      prompt="The father walks toward a glowing doorway at the end of a dark hallway, red and blue neon light spilling through, he stops and turns back toward the camera, subtle fog, slow pull back. " + STYLE),
]


def logline(msg):
    with open(LOG, "a") as f:
        f.write(msg + "\n")
    print(msg, flush=True)


def build(shot):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "wan2.2_ti2v_5B_fp16.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "wan2.2_vae.safetensors"}},
        "4": {"class_type": "LoadImage", "inputs": {"image": shot["image"]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": shot["prompt"], "clip": ["2", 0]}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG, "clip": ["2", 0]}},
        "7": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["1", 0], "shift": 8}},
        "8": {"class_type": "Wan22ImageToVideoLatent", "inputs": {"vae": ["3", 0], "width": shot["w"], "height": shot["h"], "length": 121, "batch_size": 1, "start_image": ["4", 0]}},
        "9": {"class_type": "KSampler", "inputs": {"model": ["7", 0], "seed": shot["seed"], "steps": 20, "cfg": 5, "sampler_name": "uni_pc", "scheduler": "simple", "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["8", 0], "denoise": 1}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["3", 0]}},
        "11": {"class_type": "CreateVideo", "inputs": {"images": ["10", 0], "fps": 24}},
        "12": {"class_type": "SaveVideo", "inputs": {"video": ["11", 0], "filename_prefix": "video/stranger_things_test/shot%02d" % shot["n"], "format": "auto"}},
    }


def post(g):
    req = urllib.request.Request(API + "/prompt", data=json.dumps({"prompt": g, "client_id": "stranger-project"}).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))["prompt_id"]


def history(pid):
    try:
        return json.load(urllib.request.urlopen(API + "/history/" + pid))
    except Exception:
        return {}


def main():
    todo = [int(x) for x in sys.argv[1:]]
    if not todo:
        todo = [s["n"] for s in SHOTS]
    for s in SHOTS:
        if s["n"] not in todo:
            continue
        t0 = time.time()
        pid = post(build(s))
        logline("shot%02d submitted %s" % (s["n"], pid))
        while True:
            time.sleep(5)
            h = history(pid)
            if h:
                v = list(h.values())[0]
                st = v.get("status", {})
                logline("shot%02d finished status=%s completed=%s in %ds" % (s["n"], st.get("status_str"), st.get("completed"), round(time.time() - t0)))
                if st.get("status_str") == "error":
                    logline("shot%02d ERROR: %s" % (s["n"], json.dumps(st.get("messages", []))[-1500:]))
                break
    logline("ALL SHOTS DONE")


if __name__ == "__main__":
    main()
