"""Convert every downloaded HF checkpoint folder into a pickled JEPA object.

Scans <root>/*/ for folders that contain both config.json and weights.pt,
and writes <root>/<name>/lewm_object.ckpt for each one
(a leading "hf_" is dropped from the name, so hf_pusht -> pusht).

Usage:
    python convert_checkpoints.py            # root = stable_worldmodel cache dir
    python convert_checkpoints.py /some/dir  # custom root
"""

import json
import sys
import traceback
from pathlib import Path

import stable_pretraining as spt
import stable_worldmodel as swm
import torch

from jepa import JEPA
from module import MLP, ARPredictor, Embedder


def build_model(cfg: dict) -> JEPA:
    encoder = spt.backbone.utils.vit_hf(
        cfg["encoder"]["size"],
        patch_size=cfg["encoder"]["patch_size"],
        image_size=cfg["encoder"]["image_size"],
        pretrained=False,
        use_mask_token=False,
    )

    def mlp(key: str) -> MLP:
        return MLP(
            input_dim=cfg[key]["input_dim"],
            output_dim=cfg[key]["output_dim"],
            hidden_dim=cfg[key]["hidden_dim"],
            norm_fn=torch.nn.BatchNorm1d,
        )

    return JEPA(
        encoder=encoder,
        predictor=ARPredictor(**cfg["predictor"]),
        action_encoder=Embedder(**cfg["action_encoder"]),
        projector=mlp("projector"),
        pred_proj=mlp("pred_proj"),
    )


def convert(src: Path, root: Path) -> Path:
    cfg = json.loads((src / "config.json").read_text())
    model = build_model(cfg)
    sd = torch.load(src / "weights.pt", map_location="cpu", weights_only=False)
    model.load_state_dict(sd, strict=True)

    out = root / src.name.removeprefix("hf_") / "lewm_object.ckpt"
    out.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model, out)
    return out


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(swm.data.utils.get_cache_dir())

    sources = sorted(
        p.parent for p in root.glob("*/config.json") if (p.parent / "weights.pt").is_file()
    )
    if not sources:
        print(f"No folders with config.json + weights.pt found in {root}")
        return 1

    failed = []
    for src in sources:
        print(f"[convert] {src.name} ...", flush=True)
        try:
            out = convert(src, root)
            print(f"[ok]      {out}")
        except Exception:
            traceback.print_exc()
            failed.append(src.name)

    print(f"\nConverted {len(sources) - len(failed)}/{len(sources)}")
    if failed:
        print("Failed:", ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())