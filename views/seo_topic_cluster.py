import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import random


def show_page():
    st.title("SEO Topic Cluster Generator - Test Ver")
    st.write("Create visual topic clusters for SEO content planning")

    # Input for main topic
    main_topic = st.text_input("Enter your main topic/pillar content", "Digital Marketing")

    # Input for subtopics
    st.subheader("Add Subtopics")
    col1, col2 = st.columns(2)

    with col1:
        subtopics_text = st.text_area(
            "Enter subtopics (one per line)",
            "SEO Basics\nContent Marketing\nSocial Media Strategy\nEmail Marketing\nPaid Advertising"
        )

    # Process subtopics
    subtopics = [topic.strip() for topic in subtopics_text.split('\n') if topic.strip()]

    # Advanced options
    with col2:
        st.subheader("Visualization Options")
        node_size = st.slider("Node Size", 500, 2000, 1200)
        edge_width = st.slider("Connection Width", 1, 5, 2)
        random_seed = st.slider("Layout Seed", 1, 100, 42)

        # Color scheme
        color_scheme = st.selectbox(
            "Color Scheme",
            ["Blues", "Greens", "Reds", "Purples", "Oranges"]
        )

    # Generate button
    if st.button("Generate Topic Cluster"):
        if main_topic and subtopics:
            # Create graph
            fig = generate_topic_cluster(
                main_topic,
                subtopics,
                node_size,
                edge_width,
                random_seed,
                color_scheme
            )

            # Display the graph
            st.pyplot(fig)

            # Download button
            download_button = st.download_button(
                label="Download as PNG",
                data=save_fig_to_bytes(fig),
                file_name="topic_cluster.png",
                mime="image/png"
            )

            # Generate content ideas
            st.subheader("Content Ideas")
            for i, subtopic in enumerate(subtopics):
                with st.expander(f"Content ideas for: {subtopic}"):
                    st.write(generate_content_ideas(main_topic, subtopic))
        else:
            st.error("Please enter a main topic and at least one subtopic")


def generate_topic_cluster(main_topic, subtopics, node_size, edge_width, seed, color_scheme):
    """Generate a topic cluster visualization"""
    # Create graph
    G = nx.Graph()

    # Add nodes
    G.add_node(main_topic, size=node_size * 1.5, type="main")
    for topic in subtopics:
        G.add_node(topic, size=node_size, type="sub")
        G.add_edge(main_topic, topic, weight=edge_width)

    # Add some connections between subtopics (optional)
    for i in range(min(len(subtopics) - 1, 3)):  # Add a few connections
        idx1 = random.randint(0, len(subtopics) - 1)
        idx2 = random.randint(0, len(subtopics) - 1)
        if idx1 != idx2:
            G.add_edge(subtopics[idx1], subtopics[idx2], weight=edge_width * 0.7)

    # Create figure
    plt.figure(figsize=(12, 8))

    # Set positions
    pos = nx.spring_layout(G, seed=seed)

    # Create color map
    cmap = plt.get_cmap(color_scheme)

    # Draw nodes
    main_node = nx.draw_networkx_nodes(
        G, pos,
        nodelist=[main_topic],
        node_size=node_size * 1.5,
        node_color=[cmap(0.8)],
        alpha=0.9
    )

    sub_nodes = nx.draw_networkx_nodes(
        G, pos,
        nodelist=subtopics,
        node_size=node_size,
        node_color=[cmap(0.5) for _ in subtopics],
        alpha=0.8
    )

    # Draw edges
    edges = nx.draw_networkx_edges(
        G, pos,
        width=[G[u][v]['weight'] for u, v in G.edges()],
        alpha=0.6,
        edge_color='gray'
    )

    # Draw labels
    nx.draw_networkx_labels(
        G, pos,
        font_size=10,
        font_family='sans-serif',
        font_weight='bold'
    )

    plt.axis('off')
    plt.tight_layout()

    return plt.gcf()


def save_fig_to_bytes(fig):
    """Save matplotlib figure to bytes"""
    from io import BytesIO
    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=300, bbox_inches='tight')
    buf.seek(0)
    return buf.getvalue()


def generate_content_ideas(main_topic, subtopic):
    """Generate content ideas for a subtopic"""
    ideas = [
        f"The Ultimate Guide to {subtopic} in {main_topic}",
        f"How {subtopic} Can Boost Your {main_topic} Strategy",
        f"5 {subtopic} Tactics That Will Improve Your {main_topic}",
        f"{subtopic} Case Study: Real Results in {main_topic}",
        f"{subtopic} vs. Traditional {main_topic}: What Works Better?"
    ]

    return "\n".join([f"- {idea}" for idea in ideas])


if __name__ == "__main__":
    show_page()