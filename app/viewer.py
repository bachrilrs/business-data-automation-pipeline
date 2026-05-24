#!/usr/bin/env python3

"""Author: Laroussi Labid Bachri
Streamlit viewer for pipeline figures."""

from pathlib import Path

import streamlit as st
from PIL import Image


ROOT_DIR = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT_DIR / "dashboards" / "figures"


def main() -> None:
    """Run Streamlit dashboard viewer."""

    st.set_page_config(page_title="Pipeline Results", layout="wide")

    st.title("Business Intelligence Pipeline Results")

    if not FIG_DIR.exists():
        st.warning("No results found. Please run the pipeline first.")
        return

    figures = sorted([path for path in FIG_DIR.iterdir() if path.suffix.lower() in {".png", ".jpg", ".jpeg"}])

    if not figures:
        st.warning("No figure files found in the results directory.")
        return

    st.sidebar.title("Navigation")

    selected_fig = st.sidebar.selectbox(
        "Choose a figure",
        figures,
        format_func=lambda path: path.name,
    )

    st.subheader(selected_fig.stem.replace("_", " ").title())

    image = Image.open(selected_fig)
    st.image(image, caption=selected_fig.name, use_container_width=True)


if __name__ == "__main__":
    main()