import streamlit as st
from PIL import Image
from pathlib import Path
from forms.contact import show_contact_form


def show_page():
    # --- PATH SETTINGS ---
    current_dir = Path(__file__).parent.parent.resolve()
    assets_dir = current_dir / "assets"
    styles_dir = current_dir / "styles"

    # Define file paths
    css_file = styles_dir / "main.css"
    profile_pic_file = next(assets_dir.glob('john_chin_photo.*'), None)
    resume_file = assets_dir / "Resume_John_Chin_with_reference_20250107.pdf"

    # --- GENERAL SETTINGS ---
    NAME = "John Chin"
    DESCRIPTION = (
        "Visionary eCommerce strategist with 20+ years of global experience specializing "
        "in AI integration, digital marketing, and eCommerce platform optimization."
    )
    EMAIL = "chinhotak@gmail.com"
    PHONE = "+852-60171279"
    SOCIAL_MEDIA = {
        "LinkedIn": "https://www.linkedin.com/in/john-chin-81078682/",
        "Amazon Author Page": "https://www.amazon.com/author/angry-factory",
    }
    PROJECTS = {
        "Amazon Certified Trainer & Community Ambassador": (
            "Delivered licensed training modules across Greater China. "
            "Guest speaker for Helium10 and Amazon China/USA projects. "
            "Recognized as a top holiday seller for electronics and luxury items."
        ),
        "Shopify Fashion Brand Consultant": (
            "Optimized ad spend and listings to increase profitability by 67%. "
            "Improved engagement using analytics tools."
        ),
        "AI-Powered Learning Model for Amazon Sellers": (
            "Developed a Python model achieving 80% accuracy for actionable insights. "
            "Boosted organic sales via UGC strategies."
        ),
        "Panda Ocean Inc.": (
            "Managed eCommerce operations across USA, EU5, Canada, and Japan. "
            "Transitioned brands into successful Amazon Accelerator programs."
        ),
        "Amazon Ads Optimization": (
            "Lowered CPC from $1.5 to $0.5 using data-driven strategies."
        ),
    }
    CERTIFICATIONS = [
        "Amazon Certified Trainer & Ambassador",
        "AI, Business & the Future of Work Certification (Lund University)",
    ]
    EDUCATION = [
        "Artificial Intelligence with Python Certificate (Harvard University, 2025)",
        "BBA in Hotel Management (Columbus University, 2005)",
        "Social Media Marketing Program (British Columbia Institute of Technology, 2017)",
    ]
    VOLUNTEER_WORK = [
        "Business Advisor (HSBC x Junior Achievement HK): Mentored high school students on entrepreneurship and financial literacy."
    ]

    # Load CSS
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

    # --- HERO SECTION ---
    col1, col2 = st.columns([1, 2], gap="small")
    with col1:
        if profile_pic_file:
            profile_pic = Image.open(profile_pic_file)
            st.image(profile_pic, width=230)

    with col2:
        st.title(NAME)
        st.write(DESCRIPTION)
        st.markdown(f'📧 <a href="mailto:{EMAIL}">{EMAIL}</a>', unsafe_allow_html=True)
        st.markdown(f'📱 {PHONE}')

        # Create a single column with fixed width
        btn_col, *_ = st.columns([0.3, 0.7])  # First column takes 30% of the width

        with btn_col:
            # Download Resume button
            if resume_file.exists():
                with open(resume_file, 'rb') as pdf_file:
                    PDFbyte = pdf_file.read()
                    st.download_button(
                        label="📄 Download Resume",
                        data=PDFbyte,
                        file_name=resume_file.name,
                        mime="application/pdf",
                        use_container_width=True  # Make button use full container width
                    )

            # Add spacing
            st.write("")

            # Contact button
            if 'show_form' not in st.session_state:
                st.session_state.show_form = False

            if st.button("✉️ Contact Me",
                         use_container_width=True):
                st.session_state.show_form = True

            if st.session_state.show_form:
                show_contact_form()

        # Add spacing before social media links
        st.write("")
        st.write("")

    # --- SOCIAL MEDIA ---
    cols = st.columns(len(SOCIAL_MEDIA))
    for index, (platform, link) in enumerate(SOCIAL_MEDIA.items()):
        cols[index].markdown(f"[![{platform}]({link})]({link})")

    # --- PROJECTS ---
    st.write("")  # Add some spacing
    st.header("Key Projects/Experience Highlights")
    for project, details in PROJECTS.items():
        st.markdown(f"**🏆 {project}**")
        st.write(details)
        st.write("")  # Add spacing between projects

    # --- CERTIFICATIONS ---
    st.header("Certifications")
    for cert in CERTIFICATIONS:
        st.markdown(f"- {cert}")

    # --- EDUCATION ---
    st.header("Education")
    for edu in EDUCATION:
        st.markdown(f"- {edu}")

    # --- VOLUNTEER WORK ---
    st.header("Volunteer Work")
    for work in VOLUNTEER_WORK:
        st.markdown(f"- {work}")


if __name__ == "__main__":
    show_page()