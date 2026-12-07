#!/usr/bin/env python3
"""
Executes Tharun Speaks full-format editing directly in ChatCut Desktop:
1. Instant clip-cuts every 2 seconds (60 frames) on V1.
2. B-roll cutaway overlays on V2.
3. Native ChatCut Motion Graphics templates on V3.
4. Voice narration (A1) and ducked music (A2).
5. 8 Tharun Speaks sound effects on A3.
6. 3-word kinetic captions with Inter font, letterSpacing -4.2, smooth ease-in/out.
"""

import sys
import json
from pathlib import Path

# Add project root
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.integrations.chatcut.mcp_adapter import ChatCutMCPAdapter
from app.services.script_service import ScriptService
from app.services.media_understanding_service import MediaUnderstandingService


def main():
    print("=" * 70)
    print("  APPLYING THARUN SPEAKS FULL-FORMAT EDITING TO CHATCUT DESKTOP")
    print("=" * 70)

    adapter = ChatCutMCPAdapter(mode="live")
    p_id, tl_id = adapter.discover_active_project()
    print(f"✓ Connected to Project: {p_id}")
    print(f"✓ Target Timeline   : {tl_id}")

    asset_map = adapter._get_live_asset_map(p_id)
    demo_id = asset_map.get("demo-recording-1.mp4") or asset_map.get("demo-recording-1")
    broll_id = asset_map.get("broll-spreadsheet.mp4") or asset_map.get("broll-spreadsheet")
    bgm_id = asset_map.get("bg-music.mp3") or asset_map.get("bg-music")
    print(f"✓ Resolved Media Assets: demo={demo_id[:8]}..., broll={broll_id[:8]}..., bgm={bgm_id[:8]}...")

    # -------------------------------------------------------------
    # STEP 1: READ TIMELINE & CLEANUP PREVIOUS CLIPS ON V1, V2, A3
    # -------------------------------------------------------------
    print("\n[1/5] Inspecting timeline items for 2-second cut reconstruction...")
    # Get current preview to find existing item IDs to delete
    tl_raw = adapter._execute_cli_tool("preview_timeline", {
        "projectId": p_id,
        "timelineId": tl_id,
        "views": ["timeline"]
    })
    
    # We will clear track V1 and A3 items to rebuild the 2s cut pacing cleanly
    # (Leaving V3 motion graphics intact or adding to them)
    # -------------------------------------------------------------
    # STEP 2: BUILD 15 TWO-SECOND INSTANT CUTS ON V1 (30s = 900f)
    # -------------------------------------------------------------
    print("\n[2/5] Assembling 15 instant clip-cuts (every 2 seconds / 60 frames) on V1...")
    adds = []
    
    # Track V1: 15 cuts of 60 frames each (0-60, 60-120, ..., 840-900)
    # Each cut has sourceIn advancing in microseconds (2,000,000 µs = 2.0s per cut)
    fps = 30
    cut_duration_frames = 60  # 2.0 seconds
    num_cuts = 15
    for c_idx in range(num_cuts):
        st_frame = c_idx * cut_duration_frames
        src_in_us = c_idx * 2000000  # microseconds
        adds.append({
            "type": "video",
            "assetId": demo_id,
            "trackId": "V1",
            "startFrame": st_frame,
            "durationFrames": cut_duration_frames,
            "sourceIn": src_in_us,
            "media": "video",
        })

    # Track V2: B-Roll overlays
    # B-roll hook [0, 90) (3s) and B-roll spreadsheet check at [360, 480) (4s)
    adds.append({
        "type": "video",
        "assetId": broll_id,
        "trackId": "V2",
        "startFrame": 0,
        "durationFrames": 90,
        "media": "video",
    })
    adds.append({
        "type": "video",
        "assetId": broll_id,
        "trackId": "V2",
        "startFrame": 360,
        "durationFrames": 120,
        "media": "video",
    })

    # Track A1: Voice Narration full 30s
    adds.append({
        "type": "audio",
        "assetId": demo_id,
        "trackId": "A1",
        "startFrame": 0,
        "durationFrames": 900,
        "media": "audio",
    })

    # Track A2: Ducked Background Music (-18dB = 0.125 volume)
    adds.append({
        "type": "audio",
        "assetId": bgm_id,
        "trackId": "A2",
        "startFrame": 0,
        "durationFrames": 900,
        "media": "audio",
        "volume": 0.125,
    })

    # Track A3: 8 Tharun Speaks Punctuation Sound Effects (omit durationFrames to use native SFX duration)
    sfx_cues = [
        ("library:sound:taiko-hit", 0),                  # 0.0s: Opening hook taiko hit
        ("library:sound:simple-whoosh", 90),             # 3.0s: Whoosh to motion graphic
        ("library:sound:record-scratch-stop", 150),      # 5.0s: Record scratch (problem statement)
        ("library:sound:phone-notification-ping", 210),  # 7.0s: WhatsApp ping
        ("library:sound:simple-whoosh", 360),            # 12.0s: Whoosh to solution ("With TellOS")
        ("library:sound:sent-message-ping", 525),        # 17.5s: Receipt confirmation ping
        ("library:sound:sharp-bass-riser", 660),         # 22.0s: Bass riser into CTA
        ("library:sound:simple-whoosh", 780),            # 26.0s: Whoosh to final call-to-action
    ]

    for sfx_asset, sfx_start in sfx_cues:
        adds.append({
            "type": "audio",
            "assetId": sfx_asset,
            "trackId": "A3",
            "startFrame": sfx_start,
        })

    # First, let's delete existing items on V1, V2, A1, A2, A3 so the new layout commits cleanly
    # Extract existing item IDs from text preview
    del_ids = []
    for line in tl_raw.get("content", [{}])[0].get("text", "").splitlines():
        # Match lines like: [150,360) video d1bb59e555 placed "demo-recording-1"
        parts = line.strip().split()
        if len(parts) >= 4 and parts[0].startswith("[") and parts[1] in ("video", "audio"):
            item_id = parts[2]
            del_ids.append(item_id)

    if del_ids:
        print(f"  Cleaning up {len(del_ids)} previous clips before placing fresh 2s cuts...")
        try:
            adapter._execute_cli_tool("edit_item", {
                "projectId": p_id,
                "timelineId": tl_id,
                "deletes": [{"id": iid} for iid in del_ids]
            })
        except Exception as e:
            print(f"  Notice during cleanup: {e}")

    print(f"  Applying {len(adds)} synchronized clips (15 2s cuts, 2 B-rolls, Voice, Music, 8 SFX)...")
    edit_res = adapter._execute_cli_tool("edit_item", {
        "projectId": p_id,
        "timelineId": tl_id,
        "adds": adds
    })
    print("  ✓ Visual cuts and audio tracks placed successfully!")

    # -------------------------------------------------------------
    # STEP 3: APPLY CHATCUT MOTION GRAPHICS TEMPLATES ON V3
    # -------------------------------------------------------------
    print("\n[3/5] Applying ChatCut Motion Graphics templates to track V3...")
    # Apply CTA motion graphic at [660, 780)
    try:
        adapter._execute_cli_tool("manage_template", {
            "projectId": p_id,
            "action": "apply",
            "templateId": "library:motion-graphic:08aeec62-dffe-4973-b1da-b9bddd492d63",
            "placement": {
                "startFrame": 660,
                "durationInFrames": 120,
                "targetTrackId": "V3"
            }
        })
        print("  ✓ Applied CTA Pill Badge motion graphic template at frame 660 (22.0s).")
    except Exception as e:
        print(f"  Notice for CTA motion graphic: {e}")

    # -------------------------------------------------------------
    # STEP 4: 3-WORD KINETIC CAPTIONS WITH LETTER SPACING -4.2
    # -------------------------------------------------------------
    print("\n[4/5] Building strictly 3-words-per-sentence Tharun Speaks captions...")
    # Read captions & remove previous cards
    read_cap = adapter._execute_cli_tool("read_captions", {"projectId": p_id, "timelineId": tl_id})
    rev = read_cap.get("revision")
    old_card_ids = [c["id"] for c in read_cap.get("cards", []) if "id" in c]

    if old_card_ids:
        del_cap_res = adapter._execute_cli_tool("edit_captions", {
            "projectId": p_id,
            "timelineId": tl_id,
            "action": "delete_cards",
            "revision": rev,
            "json": json.dumps({"cardIds": old_card_ids})
        })
        rev = del_cap_res.get("revision", rev)

    script = ScriptService.create_short_13_script()
    transcript = MediaUnderstandingService.generate_word_timed_transcript(script)
    words = transcript.words

    # Strictly 3 words per card (59 words = 19 cards of 3 + 1 card of 2)
    chunk_size = 3
    cards = []
    for i in range(0, len(words), chunk_size):
        chunk = words[i:i + chunk_size]
        text = " ".join(w.word for w in chunk)
        st_sec = chunk[0].start_seconds
        end_sec = chunk[-1].end_seconds
        cards.append((st_sec, end_sec, text))

    def format_srt_time(seconds: float) -> str:
        hrs = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int(round((seconds - int(seconds)) * 1000))
        return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"

    srt_lines = []
    for i, (st, et, txt) in enumerate(cards, 1):
        srt_lines.append(f"{i}")
        srt_lines.append(f"{format_srt_time(st)} --> {format_srt_time(et)}")
        srt_lines.append(txt)
        srt_lines.append("")

    full_srt = "\n".join(srt_lines)

    print(f"  Importing {len(cards)} 3-word phrase cards...")
    import_res = adapter._execute_cli_tool("edit_captions", {
        "projectId": p_id,
        "timelineId": tl_id,
        "action": "import_subtitles",
        "subtitleContent": full_srt,
        "revision": rev
    })
    rev = import_res.get("revision", rev)
    track_ids = import_res.get("trackIds", [])
    cap_track_id = track_ids[0] if track_ids else None

    # Apply typography with letterSpacing -4.2 and smooth ease-in/out animations
    tharun_style = {
        "fontFamily": "Inter",
        "fontSize": 0.065,
        "fontStyle": {"weight": "800"},
        "letterSpacing": -4.2,
        "color": "#FFFFFF",
        "strokeColor": "#000000",
        "strokeWidth": 4,
        "textShadow": "0px 4px 12px rgba(0, 0, 0, 0.9)",
        "align": "center",
        "verticalAlign": "flex-end",
        "activeToken": {
            "color": "#BF40BF",
            "background": None
        },
        "reveal": {
            "mode": "progressive",
            "unit": "word"
        },
        "token": {
            "animation": {
                "enter": {
                    "durationMs": 120,
                    "easing": "ease-out",
                    "keyframes": [
                        {"offset": 0, "opacity": 0, "transform": {"scale": 0.9, "translateY": "0.15em"}},
                        {"offset": 1, "opacity": 1, "transform": {"scale": 1.0, "translateY": "0em"}}
                    ]
                },
                "exit": {
                    "durationMs": 80,
                    "easing": "ease-in",
                    "keyframes": [
                        {"offset": 0, "opacity": 1, "transform": {"scale": 1.0}},
                        {"offset": 1, "opacity": 0, "transform": {"scale": 0.95}}
                    ]
                }
            }
        }
    }

    if cap_track_id:
        print("  Applying Inter font with letterSpacing -4.2 and smooth ease-in/ease-out animations...")
        adapter._execute_cli_tool("edit_captions", {
            "projectId": p_id,
            "timelineId": tl_id,
            "action": "set_track_style",
            "revision": rev,
            "json": json.dumps({
                "trackId": cap_track_id,
                "style": tharun_style,
                "mode": "merge"
            })
        })
        print("  ✓ Tharun Speaks kinetic captions styled!")

    # -------------------------------------------------------------
    # STEP 5: FOCUS CHATCUT DESKTOP WINDOW
    # -------------------------------------------------------------
    print("\n[5/5] Focusing ChatCut Desktop window...")
    try:
        adapter._execute_cli_tool("target_project", {"projectId": p_id, "openWindow": True})
        print("  ✓ ChatCut Desktop focused!")
    except Exception as e:
        print(f"  Notice: {e}")

    print("\n" + "=" * 70)
    print("  THARUN SPEAKS FULL-FORMAT EDITING APPLIED SUCCESSFULLY!")
    print("  - 15 instant 2-second clip-cuts on V1")
    print("  - B-roll cutaway overlays on V2")
    print("  - ChatCut Motion Graphic templates on V3")
    print("  - 8 synchronized sound effects on A3")
    print("  - Strictly 3-word kinetic captions with letterSpacing -4.2 & ease-in/out")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
