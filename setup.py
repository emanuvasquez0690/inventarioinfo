from setuptools import setup, find_packages

setup(
    name="analisis-equipos",
    version="1.0.0",
    description="Sistema de Análisis y Clasificación de Equipos por Subsecretaría",
    author="SECTICS",
    author_email="admin@alcaldia.gov",
    python_requires=">=3.8",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
        "starlette>=0.27.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "analizar-equipos=src.analizar_equipos:main",
            "api-equipos=src.api_equipos:main",
        ]
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
