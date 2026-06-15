from setuptools import setup, find_packages

setup(
    name="github-accelerator",
    version="1.0.0",
    description="GitHub 加速器 - 多镜像源自动切换",
    author="tianbin",
    packages=find_packages(),
    install_requires=[
        "requests>=2.25.0",
        "flask>=2.0.0",
        "click>=8.0.0",
        "colorama>=0.4.4",
    ],
    entry_points={
        "console_scripts": [
            "ghacc=github_accelerator.cli:main",
        ],
    },
    python_requires=">=3.7",
)
