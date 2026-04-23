#!/usr/bin/env python3
"""
AI Fashion Marketing Agent (Computer Use v2)
Usage:
    python main.py <image1> [image2 ...] [options]

Examples:
    python main.py outfits.jpg
    python main.py img1.jpg img2.jpg --brand "Outfits 25aw" --character TaiOn
    python main.py product.jpg --styles 5 --output ./campaigns/ss26
"""
import argparse
import sys
from pathlib import Path

from config.settings import Settings
from src.agent.marketing_agent import FashionMarketingAgent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="AI Fashion Marketing Agent — Computer Use powered"
    )
    parser.add_argument("images", nargs="+", help="Product image path(s)")
    parser.add_argument("--brand", "-b", default=None, help="Collection/brand name")
    parser.add_argument("--character", "-c", default="TaiOn",
                        help="Higgsfield preset character name (default: TaiOn)")
    parser.add_argument("--styles", "-s", type=int, default=3,
                        help="Number of visual styles to generate (default: 3)")
    parser.add_argument("--generations", "-g", type=int, default=24,
                        help="Images per style on Higgsfield (default: 24)")
    parser.add_argument("--threshold", "-t", type=float, default=7.0,
                        help="Image score threshold 1-10 (default: 7.0)")
    parser.add_argument("--output", "-o", default="./output",
                        help="Output directory (default: ./output)")
    parser.add_argument("--quiet", "-q", action="store_true", help="Suppress verbose logs")
    return parser.parse_args()


def main():
    args = parse_args()

    for img in args.images:
        if not Path(img).exists():
            print(f"Error: image not found — {img}", file=sys.stderr)
            sys.exit(1)

    try:
        cfg = Settings(
            output_dir=Path(args.output),
            score_threshold=args.threshold,
        )
        cfg.validate()
    except EnvironmentError as exc:
        print(f"Configuration error:\n{exc}", file=sys.stderr)
        sys.exit(1)

    agent = FashionMarketingAgent(
        output_dir=cfg.output_dir,
        character_name=args.character,
        num_styles=args.styles,
        generations_per_style=args.generations,
        score_threshold=args.threshold,
        verbose=not args.quiet,
    )
    agent.run(product_images=args.images, brand_name=args.brand)


if __name__ == "__main__":
    main()
