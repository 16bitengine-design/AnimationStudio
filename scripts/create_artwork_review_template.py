#!/usr/bin/env python3
"""Create an explicitly unapproved four-pass review template for generated artwork."""
import argparse, hashlib, json
from pathlib import Path

PASS_IDS=["brief_compliance","technical_and_visual_quality","continuity_and_episode_fit","post_repair_final_confirmation"]
SCORES=["story_action_clarity","object_accuracy","detail_and_edge_quality","lighting_and_color","composition_and_phone_readability","anatomy_and_physical_coherence","continuity"]

def build(manifest:dict, channel:str, root:Path, story:dict, episode_id:str|None=None)->dict:
    episode_story = isinstance(story.get("shots"), list) and isinstance(story.get("episode_id"), str)
    if episode_story:
        if story.get("channel_id") != channel:
            raise ValueError(f"{channel}: episode storyboard channel mismatch")
        actual_episode = story["episode_id"]
        if episode_id and episode_id != actual_episode:
            raise ValueError(f"{channel}: episode ID mismatch")
        episode_id = actual_episode
        title = story.get("topic_id", episode_id)
        shot_specs = {
            str(item.get("shot_id", "")).replace("shot-", "").zfill(2): {
                "action": item.get("visual_action", ""),
                "visual_requirement": item.get("continuity_notes", "")
            } for item in story["shots"] if isinstance(item, dict)
        }
    else:
        pilot=next((item for item in story.get("pilots",[]) if item.get("channel")==channel),None)
        if pilot is None: raise ValueError(f"{channel}: storyboard pilot not found")
        title = pilot.get("title", "")
        shot_specs={str(item[0]).zfill(2):{"action":item[2],"visual_requirement":item[3]} for item in pilot.get("shots",[])}
    assets=[a for a in manifest.get("assets",[]) if a.get("channel")==channel and (not episode_id or a.get("episode_id")==episode_id)]
    if not 1 <= len(assets) <= 50: raise ValueError(f"{channel}: expected between one and fifty generated artwork assets, found {len(assets)}")
    shot_ids=[str(a.get("shot_id","")).zfill(2) for a in assets]
    if len(set(shot_ids)) != len(shot_ids) or set(shot_ids)-set(shot_specs): raise ValueError(f"{channel}: artwork manifest contains duplicate or unknown storyboard shot IDs")
    reviews=[]
    for asset in sorted(assets,key=lambda a:str(a.get("shot_id",""))):
        path=(root/"artwork-review"/asset["file"]).resolve()
        if root.resolve() not in path.parents or not path.is_file(): raise ValueError(f"missing or unsafe artwork file: {asset.get('file')}")
        shot_id=str(asset["shot_id"]).zfill(2)
        if not shot_specs.get(shot_id,{}).get("action") or not shot_specs.get(shot_id,{}).get("visual_requirement"):
            raise ValueError(f"{channel} shot {shot_id}: storyboard requirements are missing")
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=asset.get("sha256"): raise ValueError(f"artwork hash mismatch: {asset.get('file')}")
        reviews.append({"channel":channel,"episode_id":episode_id or "inspection-pilot","episode_title":title,"shot_id":shot_id,"storyboard_action":shot_specs[shot_id]["action"],"storyboard_visual_requirement":shot_specs[shot_id]["visual_requirement"],"file":str(path.relative_to(root.resolve())),"sha256":digest,
          "passes":[{"pass_id":pid,"reviewer":"","reviewed_at_utc":"","file_sha256":digest,"checks":{check:"pending" for check in ({"brief_compliance":["storyboard_action_visible","all_named_objects_present","shot_purpose_and_framing_match","no_unrequested_story_elements"],"technical_and_visual_quality":["1080x1920_rgb_jpeg_verified","100_percent_detail_and_edges_checked","phone_size_readability_checked","lighting_color_and_physical_coherence_checked","no_generation_artifacts_or_text"],"continuity_and_episode_fit":["episode_anchor_match_checked","adjacent_shot_continuity_checked","character_prop_environment_consistency_checked","channel_visual_identity_checked"],"post_repair_final_confirmation":["final_file_reopened_and_rechecked","all_prior_defects_resolved","final_scores_confirmed","final_hash_matches_all_reviews"]}[pid])},"scores":{},"critical_defects":[],"findings":""} for pid in PASS_IDS],
          "rights_review":{"reviewed":False,"commercial_use_approved":False,"licence_evidence":""},"final_status":"pending_review"})
    return {"status":"template_only_not_approved","channel":channel,"reviews":reviews}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",type=Path,default=Path("artwork-review/review-manifest.json"))
    p.add_argument("--channel",required=True,choices=["consequence-engine","feelings-have-physics","civilizations-of-the-impossible","living-blueprint","the-unseen-connection"])
    p.add_argument("--root",type=Path,default=Path("."))
    p.add_argument("--story",type=Path,default=Path("production/inspection-pilot-storyboards.json"))
    p.add_argument("--episode-id", help="Require artwork assets and storyboard to match this episode ID.")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    data=json.loads(a.manifest.read_text(encoding="utf-8"))
    story=json.loads(a.story.read_text(encoding="utf-8"))
    result=build(data,a.channel,a.root.resolve(),story,a.episode_id)
    output=a.output or a.root/"artwork-review"/a.channel/"review-record-template.json"
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(f"Created unapproved review template for {len(result['reviews'])} {a.channel} images: {output}")

if __name__=="__main__": main()
