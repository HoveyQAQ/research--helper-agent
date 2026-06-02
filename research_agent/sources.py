from typing import List

from .models import Paper


def fixture_papers() -> List[Paper]:
    return [
        Paper(
            title="Light Field Image Super-Resolution with State Space Models",
            abstract=(
                "A light field super-resolution method using angular-spatial feature "
                "fusion, state space sequence modeling, PSNR, SSIM, and PyTorch code."
            ),
            url="https://example.test/light-field-ssm",
            source="fixture",
            year=2025,
            code_url="https://github.com/example/light-field-ssm",
        ),
        Paper(
            title="Mamba for Efficient Visual Reconstruction",
            abstract=(
                "This work studies Mamba blocks for image reconstruction and efficient "
                "long-range dependency modeling."
            ),
            url="https://example.test/mamba-reconstruction",
            source="fixture",
            year=2024,
            code_url="https://github.com/example/mamba-reconstruction",
        ),
        Paper(
            title="Wireless Semantic Communication Survey",
            abstract=(
                "A survey of semantic communication, channel coding, and deep joint "
                "source-channel coding for information and communication engineering."
            ),
            url="https://example.test/semantic-communication",
            source="fixture",
            year=2024,
            code_url=None,
        ),
    ]

