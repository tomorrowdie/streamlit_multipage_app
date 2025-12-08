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
    resume_file = assets_dir / "Resume John Chin Harvard AI 2025.docx"
    profile_pdf_file = assets_dir / "John Chin Self Intro and Profile 20251208.pdf"

    # --- GENERAL SETTINGS ---
    NAME = "John Chin"
    HEADLINE = "E-commerce Veteran & AI Automation Specialist"
    BIO = (
        "E-commerce veteran with 20+ years of experience and former Amazon Certified Trainer (China Region). "
        "I specialize in bridging the gap between traditional retail and cutting-edge technology. "
        "After managing multiple startup brands, I now build custom AI automation tools that turn "
        "complex data into actionable growth strategies."
    )
    EMAIL = "chinhotak@gmail.com"
    PHONE = "+852-60171279"
    SOCIAL_MEDIA = {
        "LinkedIn": "https://www.linkedin.com/in/john-chin-81078682/",
        "GitHub": "https://github.com/tomorrowdie/amazon-data-studio",
        "Canva": "https://www.canva.com/design/DAF6nIIMhqc/YYkfvJX95wv_e1Tk-f_tEA/edit?utm_content=DAF6nIIMhqc&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton",
        "Amazon": "https://www.amazon.com/author/angry-factory",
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
    VOLUNTEER_WORK = {
        "JA/HSBC Volunteer Business Advisor": "Mentored high school students on entrepreneurship and financial literacy."
    }

    # Load CSS
    with open(css_file) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

    # --- HERO SECTION ---
    col1, col2 = st.columns([1, 3], gap="small")
    with col1:
        if profile_pic_file:
            profile_pic = Image.open(profile_pic_file)
            st.image(profile_pic, width=230)

    with col2:
        st.title(NAME)
        st.markdown(f"### <span style='color: grey;'>{HEADLINE}</span>", unsafe_allow_html=True)
        st.write(BIO)

        # Download buttons
        btn_col1, btn_col2, spacer = st.columns([0.25, 0.25, 0.5])

        with btn_col1:
            if resume_file.exists():
                with open(resume_file, 'rb') as file:
                    file_data = file.read()
                    st.download_button(
                        label="📄 Download Resume",
                        data=file_data,
                        file_name=resume_file.name,
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )

        with btn_col2:
            if profile_pdf_file.exists():
                with open(profile_pdf_file, 'rb') as file:
                    file_data = file.read()
                    st.download_button(
                        label="📂 Download Full Profile",
                        data=file_data,
                        file_name=profile_pdf_file.name,
                        mime="application/pdf",
                        use_container_width=True,
                        type="secondary"
                    )

    # --- SOCIAL LINKS BAR ---
    st.write("")
    cols = st.columns(len(SOCIAL_MEDIA))
    for index, (platform, link) in enumerate(SOCIAL_MEDIA.items()):
        with cols[index]:
            st.markdown(f"[🔗 {platform}]({link})", unsafe_allow_html=True)

    # --- TABBED CONTENT ---
    st.write("")
    st.write("")

    tab1, tab2, tab3 = st.tabs(["Experience 🏆", "Skills & Education 📜", "Volunteer ❤️"])

    with tab1:
        for i, (project, details) in enumerate(PROJECTS.items()):
            st.subheader(project)
            st.write(details)
            if i < len(PROJECTS) - 1:
                st.divider()

    with tab2:
        st.subheader("Certifications")
        for cert in CERTIFICATIONS:
            st.markdown(f"- {cert}")

        st.write("")
        st.subheader("Education")
        for edu in EDUCATION:
            st.markdown(f"- {edu}")

    with tab3:
        st.subheader("Volunteer Work")
        for role, description in VOLUNTEER_WORK.items():
            st.markdown(f"**{role}**")
            st.write(description)


if __name__ == "__main__":
    show_page()