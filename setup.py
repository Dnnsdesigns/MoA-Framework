"""
Setup script for the MoA Framework.
"""

from setuptools import setup, find_packages

# Read the contents of README file
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="moa-framework",
    version="1.0.0",
    author="MoA Framework Team",
    author_email="contact@moa-framework.dev",
    description="A modular, reflective, temporally-aware multi-agent system",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/moa-framework",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: System :: Distributed Computing",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.1.0",
            "black>=23.12.0",
            "flake8>=6.1.0",
            "mypy>=1.8.0",
        ],
        "docs": [
            "sphinx>=7.2.0",
            "sphinx-rtd-theme>=2.0.0",
        ],
        "full": [
            "chromadb>=0.4.0",
            "faiss-cpu>=1.7.4",
            "celery>=5.3.0",
            "redis>=5.0.0",
            "prometheus-client>=0.19.0",
            "docker>=6.1.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "moa-demo=demo:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["prompts/*.txt", "config/*.yaml", "config/*.json"],
    },
    keywords="multi-agent, ai, coordination, workflow, automation, agents",
    project_urls={
        "Bug Reports": "https://github.com/your-org/moa-framework/issues",
        "Source": "https://github.com/your-org/moa-framework",
        "Documentation": "https://moa-framework.readthedocs.io/",
    },
)