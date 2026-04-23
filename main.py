#!/usr/bin/env python3
"""
AI Fashion Marketing Agent
Usage:
    python main.py <image1> [image2 ...] [--brand "Brand Name"] [--output ./output]
"""
import argparse
import sys
from pathlib import Path

from config.settings import Settings
from src.agent.marketing_agent import FashionMarketingAgent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="AI Fashion Marketing Agent — generates photo + video campaigns automatically"
    )
    parser.add_argument("images", nargs="+", help="Path(s) to product image(s)")
    parser.add_argument("--brand", "-b", default=None, help="Brand name (auto-detected if omitted)")
    parser.add_argument("--output", "-o", default="./output", help="Output directory (default: ./output)")
    parser.add_argument("--threshold", "-t", type=float, default=7.0, help="Image score threshold 1-10 (default: 7.0)")
    parser.add_argument("--images-per-style", "-n", type=int, default=4, help="Images to generate per style (default: 4)")
    return parser.parse_args()


def main():
    args = parse_args()

    for img_path in args.images:
        if not Path(img_path).exists():
            print(f"Error: image not found: {img_path}", file=sys.stderr)
            sys.exit(1)

    try:
        cfg = Settings(
            output_dir=Path(args.output),
            score_threshold=args.threshold,
            images_per_style=args.images_per_style,
        )
        cfg.validate()
    except EnvironmentError as e:
        print(f"Configuration error:\n{e}", file=sys.stderr)
        sys.exit(1)

    with FashionMarketingAgent(
        output_dir=cfg.output_dir,
        score_threshold=cfg.score_threshold,
        images_per_style=cfg.images_per_style,
    ) as agent:
        zip_path = agent.run(product_images=args.images, brand_name=args.brand)

    print(f"Campaign package ready: {zip_path}")


if __name__ == "__main__":
    main()
