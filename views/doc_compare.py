# import streamlit as st
# import os
# import difflib
# import tempfile
# import fitz  # PyMuPDF
# import docx
# from docx import Document
# import io
# import base64
# from difflib import HtmlDiff
# import pandas as pd
#
#
# def show_page():
#     st.title("Document Comparison Tool")
#     st.write("Compare two documents and visualize their differences")
#
#     # Set comparison level variable
#     diff_level = st.radio(
#         "Comparison Level:",
#         ["Line Level", "Character Level"],
#         horizontal=True
#     )
#
#     # Tabs for different input methods
#     input_method = st.radio(
#         "Choose input method:",
#         ["Upload Files", "Enter Text"],
#         horizontal=True
#     )
#
#     if input_method == "Upload Files":
#         # File upload columns
#         col1, col2 = st.columns(2)
#
#         with col1:
#             st.subheader("Original Document")
#             file1 = st.file_uploader("Upload original document",
#                                      type=["docx", "pdf", "txt"],
#                                      key="file1")
#
#         with col2:
#             st.subheader("Modified Document")
#             file2 = st.file_uploader("Upload modified document",
#                                      type=["docx", "pdf", "txt"],
#                                      key="file2")
#
#         # Show warning if different file types
#         if file1 and file2:
#             ext1 = os.path.splitext(file1.name)[1].lower()
#             ext2 = os.path.splitext(file2.name)[1].lower()
#
#             if ext1 != ext2:
#                 st.warning("File types are different, which may affect comparison results")
#
#     else:  # Enter Text option
#         # Text input areas similar to Google Translate
#         col1, col2 = st.columns(2)
#
#         with col1:
#             st.subheader("Original Text")
#             text1_input = st.text_area("Enter original text here", height=300)
#
#         with col2:
#             st.subheader("Modified Text")
#             text2_input = st.text_area("Enter modified text here", height=300)
#
#     # Compare button
#     if st.button("Compare Documents"):
#         if input_method == "Upload Files":
#             if not file1:
#                 st.error("Please upload an original document")
#                 return
#
#             if not file2:
#                 st.error("Please upload a modified document")
#                 return
#
#             with st.spinner("Analyzing documents..."):
#                 try:
#                     # Extract text from files
#                     ext1 = os.path.splitext(file1.name)[1].lower()
#                     ext2 = os.path.splitext(file2.name)[1].lower()
#
#                     # Process original document
#                     if ext1 == '.docx':
#                         text1 = extract_text_from_docx(file1)
#                     elif ext1 == '.pdf':
#                         text1 = extract_text_from_pdf(file1)
#                     elif ext1 == '.txt':
#                         text1 = file1.getvalue().decode('utf-8')
#                     else:
#                         st.error(f"Unsupported file format: {ext1}")
#                         return
#
#                     # Process modified document
#                     if ext2 == '.docx':
#                         text2 = extract_text_from_docx(file2)
#                     elif ext2 == '.pdf':
#                         text2 = extract_text_from_pdf(file2)
#                     elif ext2 == '.txt':
#                         text2 = file2.getvalue().decode('utf-8')
#                     else:
#                         st.error(f"Unsupported file format: {ext2}")
#                         return
#
#                     # Perform comparison based on selected level
#                     if diff_level == "Character Level":
#                         compare_text_character(text1, text2)
#                     else:
#                         compare_text_line(text1, text2)
#
#                 except Exception as e:
#                     st.error(f"Error during comparison: {str(e)}")
#                     return
#         else:  # Text input method
#             if not text1_input.strip():
#                 st.error("Please enter original text")
#                 return
#
#             if not text2_input.strip():
#                 st.error("Please enter modified text")
#                 return
#
#             # Perform comparison based on selected level
#             if diff_level == "Character Level":
#                 compare_text_character(text1_input, text2_input)
#             else:
#                 compare_text_line(text1_input, text2_input)
#
#         st.success("Comparison completed")
#
#
# def extract_text_from_docx(file):
#     """Extract text from a DOCX file"""
#     bytes_data = file.getvalue()
#     doc = docx.Document(io.BytesIO(bytes_data))
#     paragraphs = []
#     for para in doc.paragraphs:
#         paragraphs.append(para.text)
#     return '\n'.join(paragraphs)
#
#
# def extract_text_from_pdf(file):
#     """Extract text from a PDF file"""
#     bytes_data = file.getvalue()
#     doc = fitz.open(stream=bytes_data, filetype="pdf")
#     text = ""
#     for page in doc:
#         text += page.get_text()
#     return text
#
#
# def compare_text_line(text1, text2):
#     """Line-level text comparison using HtmlDiff()"""
#     # Split text into lines
#     lines1 = text1.splitlines()
#     lines2 = text2.splitlines()
#
#     # Generate an HTML diff with line-level changes
#     diff_html = HtmlDiff().make_file(lines1, lines2, context=True, numlines=2)
#
#     # Enhance HTML styling for better readability
#     enhanced_diff_html = diff_html.replace(
#         '<style type="text/css">',
#         '''<style type="text/css">
#         body {
#             font-family: Arial, sans-serif;
#             margin: 20px;
#             background-color: #1e1e1e;
#             color: white;
#         }
#         table.diff {
#             font-family: monospace;
#             font-size: 16px;
#             border: 1px solid #444;
#             border-collapse: collapse;
#             width: 100%;
#             margin-bottom: 20px;
#         }
#         .diff_header {
#             background-color: #2d2d2d;
#             padding: 8px;
#             text-align: right;
#             border: 1px solid #444;
#             color: white;
#         }
#         td.diff_header {
#             text-align: right;
#             padding-right: 10px;
#             background-color: #2d2d2d;
#             color: white;
#         }
#         .diff_next {
#             background-color: #2d2d2d;
#             padding: 8px;
#             border: 1px solid #444;
#             color: white;
#         }
#         .diff_add {
#             background-color: #a6f3a6;
#             padding: 8px;
#             border: 1px solid #444;
#             color: black;
#         }
#         .diff_chg {
#             background-color: #ffff77;
#             padding: 8px;
#             border: 1px solid #444;
#             color: black;
#         }
#         .diff_sub {
#             background-color: #ffaaaa;
#             padding: 8px;
#             border: 1px solid #444;
#             color: black;
#         }
#         td {
#             padding: 8px;
#             border: 1px solid #444;
#         }
#
#         /* Legend styling */
#         table[summary="Legends"] {
#             background-color: #2d2d2d;
#             color: white;
#             border: 1px solid #444;
#             margin-top: 20px;
#         }
#
#         table[summary="Legends"] th {
#             background-color: #2d2d2d;
#             color: white;
#             padding: 8px;
#             border: 1px solid #444;
#         }
#
#         table[summary="Legends"] td {
#             padding: 8px;
#             border: 1px solid #444;
#         }
#
#         /* Links table inside legends */
#         table[summary="Links"] {
#             background-color: #2d2d2d;
#             border: 1px solid #444;
#         }
#
#         table[summary="Links"] th {
#             background-color: #2d2d2d;
#             color: white;
#             border: 1px solid #444;
#         }
#
#         table[summary="Links"] td {
#             color: white;
#             border: 1px solid #444;
#         }
#
#         /* Colors table inside legends */
#         table[summary="Colors"] {
#             background-color: #2d2d2d;
#             border: 1px solid #444;
#         }
#
#         table[summary="Colors"] th {
#             background-color: #2d2d2d;
#             color: white;
#             border: 1px solid #444;
#         }
#
#         /* Scrollbar styling */
#         ::-webkit-scrollbar {
#             width: 12px;
#             height: 12px;
#         }
#
#         ::-webkit-scrollbar-track {
#             background: #2d2d2d;
#         }
#
#         ::-webkit-scrollbar-thumb {
#             background: #555;
#             border-radius: 6px;
#         }
#
#         ::-webkit-scrollbar-thumb:hover {
#             background: #777;
#         }
#         '''
#     )
#
#     # Display HTML diff directly in the browser with improved styling
#     st.subheader("Line-by-Line Comparison")
#
#     # Display the HTML directly in the app
#     st.components.v1.html(enhanced_diff_html, height=600, scrolling=True)
#
#     # Also provide download option
#     b64 = base64.b64encode(diff_html.encode()).decode()
#     href = f'<a href="data:text/html;base64,{b64}" download="diff_report.html">Download HTML Comparison Report</a>'
#     st.markdown(href, unsafe_allow_html=True)
#
#     # Also display a diff summary
#     diff = list(difflib.unified_diff(lines1, lines2, lineterm='', n=3))
#     if diff:
#         st.subheader("Summary of Changes")
#         st.text('\n'.join(diff))
#
#         # Count additions and deletions
#         added = sum(1 for line in diff if line.startswith('+') and not line.startswith('+++'))
#         removed = sum(1 for line in diff if line.startswith('-') and not line.startswith('---'))
#         st.info(f"Summary: {added} additions, {removed} removals")
#     else:
#         st.success("The documents are identical!")
#
#
# def compare_text_character(text1, text2):
#     """Character-level text comparison using SequenceMatcher"""
#     st.subheader("Character-Level Comparison")
#
#     # Process the differences
#     matcher = difflib.SequenceMatcher(None, text1, text2)
#     opcodes = list(matcher.get_opcodes())
#
#     # Create HTML table similar to line-level diff
#     html_parts = []
#     html_parts.append('''
#     <style>
#         body {
#             font-family: monospace;
#             margin: 20px;
#             background-color: #1e1e1e;
#             color: white;
#         }
#         table.char-diff {
#             font-family: monospace;
#             font-size: 16px;
#             border: 1px solid #444;
#             border-collapse: collapse;
#             width: 100%;
#             margin-bottom: 20px;
#         }
#         .diff-header {
#             background-color: #2d2d2d;
#             padding: 8px;
#             text-align: right;
#             border: 1px solid #444;
#             color: white;
#             width: 40px;
#         }
#         .original-cell {
#             padding: 8px;
#             border: 1px solid #444;
#             text-align: left;
#         }
#         .modified-cell {
#             padding: 8px;
#             border: 1px solid #444;
#             text-align: left;
#         }
#         .equal {
#             background-color: #1e1e1e;
#         }
#         .insert {
#             background-color: #a6f3a6;
#             color: black;
#         }
#         .delete {
#             background-color: #ffaaaa;
#             color: black;
#         }
#         .replace-original {
#             background-color: #ffaaaa;
#             color: black;
#         }
#         .replace-modified {
#             background-color: #a6f3a6;
#             color: black;
#         }
#         /* Scrollbar styling */
#         ::-webkit-scrollbar {
#             width: 12px;
#             height: 12px;
#         }
#         ::-webkit-scrollbar-track {
#             background: #2d2d2d;
#         }
#         ::-webkit-scrollbar-thumb {
#             background: #555;
#             border-radius: 6px;
#         }
#         ::-webkit-scrollbar-thumb:hover {
#             background: #777;
#         }
#         /* Legend styling */
#         .legend-table {
#             background-color: #2d2d2d;
#             color: white;
#             border: 1px solid #444;
#             margin-top: 20px;
#             width: 100%;
#         }
#         .legend-header {
#             background-color: #2d2d2d;
#             color: white;
#             padding: 8px;
#             border: 1px solid #444;
#             text-align: center;
#         }
#         .legend-cell {
#             padding: 8px;
#             border: 1px solid #444;
#         }
#         .legend-added {
#             background-color: #a6f3a6;
#             color: black;
#             padding: 8px;
#             text-align: center;
#         }
#         .legend-deleted {
#             background-color: #ffaaaa;
#             color: black;
#             padding: 8px;
#             text-align: center;
#         }
#         .legend-changed {
#             background-color: #ffff77;
#             color: black;
#             padding: 8px;
#             text-align: center;
#         }
#     </style>
#     <table class="char-diff">
#         <tr>
#             <th class="diff-header">#</th>
#             <th class="original-cell" style="background-color: #2d2d2d;">Original</th>
#             <th class="modified-cell" style="background-color: #2d2d2d;">Modified</th>
#         </tr>
#     ''')
#
#     # Add rows for each opcode
#     for i, (tag, i1, i2, j1, j2) in enumerate(opcodes):
#         # Row number
#         row_num = i
#
#         if tag == 'equal':
#             html_parts.append(f'''
#             <tr>
#                 <td class="diff-header">{row_num}</td>
#                 <td class="original-cell equal">{text1[i1:i2]}</td>
#                 <td class="modified-cell equal">{text2[j1:j2]}</td>
#             </tr>
#             ''')
#         elif tag == 'replace':
#             html_parts.append(f'''
#             <tr>
#                 <td class="diff-header">{row_num}</td>
#                 <td class="original-cell replace-original">{text1[i1:i2]}</td>
#                 <td class="modified-cell replace-modified">{text2[j1:j2]}</td>
#             </tr>
#             ''')
#         elif tag == 'delete':
#             html_parts.append(f'''
#             <tr>
#                 <td class="diff-header">{row_num}</td>
#                 <td class="original-cell delete">{text1[i1:i2]}</td>
#                 <td class="modified-cell"></td>
#             </tr>
#             ''')
#         elif tag == 'insert':
#             html_parts.append(f'''
#             <tr>
#                 <td class="diff-header">{row_num}</td>
#                 <td class="original-cell"></td>
#                 <td class="modified-cell insert">{text2[j1:j2]}</td>
#             </tr>
#             ''')
#
#     # Close the table
#     html_parts.append('</table>')
#
#     # Add legend
#     html_parts.append('''
#     <table class="legend-table">
#         <tr>
#             <th class="legend-header" colspan="2">Legends</th>
#         </tr>
#         <tr>
#             <td class="legend-cell" style="width: 100px;">Added</td>
#             <td class="legend-added">Added text appears like this</td>
#         </tr>
#         <tr>
#             <td class="legend-cell">Deleted</td>
#             <td class="legend-deleted">Deleted text appears like this</td>
#         </tr>
#         <tr>
#             <td class="legend-cell">Changed</td>
#             <td class="legend-changed">Changed content is highlighted</td>
#         </tr>
#     </table>
#     ''')
#
#     # Combine all HTML parts
#     complete_html = ''.join(html_parts)
#
#     # Display the HTML
#     st.components.v1.html(complete_html, height=600, scrolling=True)
#
#     # Count changes for summary
#     added = sum(1 for tag, _, _, j1, j2 in opcodes if tag == 'insert')
#     deleted = sum(1 for tag, i1, i2, _, _ in opcodes if tag == 'delete')
#     replaced = sum(1 for tag, i1, i2, j1, j2 in opcodes if tag == 'replace')
#
#     # Display summary
#     if added > 0 or deleted > 0 or replaced > 0:
#         st.info(f"Summary: {added} additions, {deleted} deletions, {replaced} modifications")
#     else:
#         st.success("The documents are identical!")
#
#     # Provide download option for the HTML report
#     b64 = base64.b64encode(complete_html.encode()).decode()
#     href = f'<a href="data:text/html;base64,{b64}" download="character_diff_report.html">Download HTML Comparison Report</a>'
#     st.markdown(href, unsafe_allow_html=True)
#
#
# # Only run this if the script is run directly
# if __name__ == "__main__":
#     # This isn't needed in a multi-page app, but helpful for direct execution
#     st.set_page_config(page_title="Document Comparison Tool", layout="wide")
#     show_page()

import streamlit as st
import os
import difflib
import tempfile
import fitz  # PyMuPDF
import docx
from docx import Document
import io
import base64
from difflib import HtmlDiff
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re


def show_page():
    st.title("Document Comparison Tool")
    st.write("Compare two documents and visualize their differences")

    # Set comparison level variable
    diff_level = st.radio(
        "Comparison Level:",
        ["Line Level", "Character Level", "Fuzzy Matching"],
        horizontal=True
    )

    # Tabs for different input methods
    input_method = st.radio(
        "Choose input method:",
        ["Upload Files", "Enter Text"],
        horizontal=True
    )

    if input_method == "Upload Files":
        # File upload columns
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Original Document")
            file1 = st.file_uploader("Upload original document",
                                     type=["docx", "pdf", "txt"],
                                     key="file1")

        with col2:
            st.subheader("Modified Document")
            file2 = st.file_uploader("Upload modified document",
                                     type=["docx", "pdf", "txt"],
                                     key="file2")

        # Show warning if different file types
        if file1 and file2:
            ext1 = os.path.splitext(file1.name)[1].lower()
            ext2 = os.path.splitext(file2.name)[1].lower()

            if ext1 != ext2:
                st.warning("File types are different, which may affect comparison results")

    else:  # Enter Text option
        # Text input areas similar to Google Translate
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Original Text")
            text1_input = st.text_area("Enter original text here", height=300)

        with col2:
            st.subheader("Modified Text")
            text2_input = st.text_area("Enter modified text here", height=300)

    # Fuzzy matching settings if that option is selected
    if diff_level == "Fuzzy Matching":
        st.subheader("Fuzzy Matching Settings")

        col1, col2 = st.columns(2)

        with col1:
            similarity_threshold = st.slider(
                "Similarity Threshold (%)",
                min_value=50,
                max_value=100,
                value=70,
                help="Text segments with similarity percentage above this threshold will be considered matches"
            )

            comparison_unit = st.radio(
                "Compare by:",
                ["Sentence", "Paragraph", "Word Chunks"],
                horizontal=True,
                help="Choose how to break down the document for comparison"
            )

        with col2:
            algorithm = st.radio(
                "Similarity Algorithm:",
                ["Cosine Similarity (TF-IDF)", "Jaccard Similarity", "Levenshtein Distance"],
                horizontal=True,
                help="Different algorithms for measuring text similarity"
            )

            if comparison_unit == "Word Chunks":
                chunk_size = st.slider(
                    "Chunk Size (words)",
                    min_value=5,
                    max_value=50,
                    value=20,
                    help="Number of words per chunk for comparison"
                )

    # Compare button
    if st.button("Compare Documents"):
        if input_method == "Upload Files":
            if not file1:
                st.error("Please upload an original document")
                return

            if not file2:
                st.error("Please upload a modified document")
                return

            with st.spinner("Analyzing documents..."):
                try:
                    # Extract text from files
                    ext1 = os.path.splitext(file1.name)[1].lower()
                    ext2 = os.path.splitext(file2.name)[1].lower()

                    # Process original document
                    if ext1 == '.docx':
                        text1 = extract_text_from_docx(file1)
                    elif ext1 == '.pdf':
                        text1 = extract_text_from_pdf(file1)
                    elif ext1 == '.txt':
                        text1 = file1.getvalue().decode('utf-8')
                    else:
                        st.error(f"Unsupported file format: {ext1}")
                        return

                    # Process modified document
                    if ext2 == '.docx':
                        text2 = extract_text_from_docx(file2)
                    elif ext2 == '.pdf':
                        text2 = extract_text_from_pdf(file2)
                    elif ext2 == '.txt':
                        text2 = file2.getvalue().decode('utf-8')
                    else:
                        st.error(f"Unsupported file format: {ext2}")
                        return

                    # Perform comparison based on selected level
                    if diff_level == "Character Level":
                        compare_text_character(text1, text2)
                    elif diff_level == "Fuzzy Matching":
                        fuzzy_compare(text1, text2, similarity_threshold / 100,
                                      comparison_unit, algorithm,
                                      chunk_size if comparison_unit == "Word Chunks" else None)
                    else:  # Line Level
                        compare_text_line(text1, text2)

                except Exception as e:
                    st.error(f"Error during comparison: {str(e)}")
                    return
        else:  # Text input method
            if not text1_input.strip():
                st.error("Please enter original text")
                return

            if not text2_input.strip():
                st.error("Please enter modified text")
                return

            # Perform comparison based on selected level
            if diff_level == "Character Level":
                compare_text_character(text1_input, text2_input)
            elif diff_level == "Fuzzy Matching":
                fuzzy_compare(text1_input, text2_input, similarity_threshold / 100,
                              comparison_unit, algorithm,
                              chunk_size if comparison_unit == "Word Chunks" else None)
            else:  # Line Level
                compare_text_line(text1_input, text2_input)

        st.success("Comparison completed")


def extract_text_from_docx(file):
    """Extract text from a DOCX file"""
    bytes_data = file.getvalue()
    doc = docx.Document(io.BytesIO(bytes_data))
    paragraphs = []
    for para in doc.paragraphs:
        paragraphs.append(para.text)
    return '\n'.join(paragraphs)


def extract_text_from_pdf(file):
    """Extract text from a PDF file"""
    bytes_data = file.getvalue()
    doc = fitz.open(stream=bytes_data, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text


def compare_text_line(text1, text2):
    """Line-level text comparison using HtmlDiff()"""
    # Split text into lines
    lines1 = text1.splitlines()
    lines2 = text2.splitlines()

    # Generate an HTML diff with line-level changes
    diff_html = HtmlDiff().make_file(lines1, lines2, context=True, numlines=2)

    # Enhance HTML styling for better readability
    enhanced_diff_html = diff_html.replace(
        '<style type="text/css">',
        '''<style type="text/css">
        body { 
            font-family: Arial, sans-serif; 
            margin: 20px;
            background-color: #1e1e1e; 
            color: white;
        }
        table.diff { 
            font-family: monospace; 
            font-size: 16px; 
            border: 1px solid #444; 
            border-collapse: collapse; 
            width: 100%;
            margin-bottom: 20px;
        }
        .diff_header { 
            background-color: #2d2d2d; 
            padding: 8px; 
            text-align: right; 
            border: 1px solid #444;
            color: white;
        }
        td.diff_header { 
            text-align: right; 
            padding-right: 10px;
            background-color: #2d2d2d;
            color: white;
        }
        .diff_next { 
            background-color: #2d2d2d; 
            padding: 8px; 
            border: 1px solid #444;
            color: white;
        }
        .diff_add { 
            background-color: #a6f3a6; 
            padding: 8px; 
            border: 1px solid #444;
            color: black;
        }
        .diff_chg { 
            background-color: #ffff77; 
            padding: 8px; 
            border: 1px solid #444;
            color: black;
        }
        .diff_sub { 
            background-color: #ffaaaa; 
            padding: 8px; 
            border: 1px solid #444;
            color: black;
        }
        td { 
            padding: 8px; 
            border: 1px solid #444;
        }

        /* Legend styling */
        table[summary="Legends"] {
            background-color: #2d2d2d;
            color: white;
            border: 1px solid #444;
            margin-top: 20px;
        }

        table[summary="Legends"] th {
            background-color: #2d2d2d;
            color: white;
            padding: 8px;
            border: 1px solid #444;
        }

        table[summary="Legends"] td {
            padding: 8px;
            border: 1px solid #444;
        }

        /* Links table inside legends */
        table[summary="Links"] {
            background-color: #2d2d2d;
            border: 1px solid #444;
        }

        table[summary="Links"] th {
            background-color: #2d2d2d;
            color: white;
            border: 1px solid #444;
        }

        table[summary="Links"] td {
            color: white;
            border: 1px solid #444;
        }

        /* Colors table inside legends */
        table[summary="Colors"] {
            background-color: #2d2d2d;
            border: 1px solid #444;
        }

        table[summary="Colors"] th {
            background-color: #2d2d2d;
            color: white;
            border: 1px solid #444;
        }

        /* Scrollbar styling */
        ::-webkit-scrollbar {
            width: 12px;
            height: 12px;
        }

        ::-webkit-scrollbar-track {
            background: #2d2d2d;
        }

        ::-webkit-scrollbar-thumb {
            background: #555;
            border-radius: 6px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #777;
        }
        '''
    )

    # Display HTML diff directly in the browser with improved styling
    st.subheader("Line-by-Line Comparison")

    # Display the HTML directly in the app
    st.components.v1.html(enhanced_diff_html, height=600, scrolling=True)

    # Also provide download option
    b64 = base64.b64encode(diff_html.encode()).decode()
    href = f'<a href="data:text/html;base64,{b64}" download="diff_report.html">Download HTML Comparison Report</a>'
    st.markdown(href, unsafe_allow_html=True)

    # Also display a diff summary
    diff = list(difflib.unified_diff(lines1, lines2, lineterm='', n=3))
    if diff:
        st.subheader("Summary of Changes")
        st.text('\n'.join(diff))

        # Count additions and deletions
        added = sum(1 for line in diff if line.startswith('+') and not line.startswith('+++'))
        removed = sum(1 for line in diff if line.startswith('-') and not line.startswith('---'))
        st.info(f"Summary: {added} additions, {removed} removals")
    else:
        st.success("The documents are identical!")


def compare_text_character(text1, text2):
    """Character-level text comparison using SequenceMatcher"""
    st.subheader("Character-Level Comparison")

    # Process the differences
    matcher = difflib.SequenceMatcher(None, text1, text2)
    opcodes = list(matcher.get_opcodes())

    # Create HTML table similar to line-level diff
    html_parts = []
    html_parts.append('''
    <style>
        body { 
            font-family: monospace;
            margin: 20px;
            background-color: #1e1e1e; 
            color: white;
        }
        table.char-diff { 
            font-family: monospace; 
            font-size: 16px; 
            border: 1px solid #444; 
            border-collapse: collapse; 
            width: 100%;
            margin-bottom: 20px;
        }
        .diff-header { 
            background-color: #2d2d2d; 
            padding: 8px; 
            text-align: right; 
            border: 1px solid #444;
            color: white;
            width: 40px;
        }
        .original-cell { 
            padding: 8px; 
            border: 1px solid #444;
            text-align: left;
        }
        .modified-cell { 
            padding: 8px; 
            border: 1px solid #444;
            text-align: left;
        }
        .equal {
            background-color: #1e1e1e;
        }
        .insert {
            background-color: #a6f3a6;
            color: black;
        }
        .delete {
            background-color: #ffaaaa;
            color: black;
        }
        .replace-original {
            background-color: #ffaaaa;
            color: black;
        }
        .replace-modified {
            background-color: #a6f3a6;
            color: black;
        }
        /* Scrollbar styling */
        ::-webkit-scrollbar {
            width: 12px;
            height: 12px;
        }
        ::-webkit-scrollbar-track {
            background: #2d2d2d;
        }
        ::-webkit-scrollbar-thumb {
            background: #555;
            border-radius: 6px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #777;
        }
        /* Legend styling */
        .legend-table {
            background-color: #2d2d2d;
            color: white;
            border: 1px solid #444;
            margin-top: 20px;
            width: 100%;
        }
        .legend-header {
            background-color: #2d2d2d;
            color: white;
            padding: 8px;
            border: 1px solid #444;
            text-align: center;
        }
        .legend-cell {
            padding: 8px;
            border: 1px solid #444;
        }
        .legend-added {
            background-color: #a6f3a6;
            color: black;
            padding: 8px;
            text-align: center;
        }
        .legend-deleted {
            background-color: #ffaaaa;
            color: black;
            padding: 8px;
            text-align: center;
        }
        .legend-changed {
            background-color: #ffff77;
            color: black;
            padding: 8px;
            text-align: center;
        }
    </style>
    <table class="char-diff">
        <tr>
            <th class="diff-header">#</th>
            <th class="original-cell" style="background-color: #2d2d2d;">Original</th>
            <th class="modified-cell" style="background-color: #2d2d2d;">Modified</th>
        </tr>
    ''')

    # Add rows for each opcode
    for i, (tag, i1, i2, j1, j2) in enumerate(opcodes):
        # Row number
        row_num = i

        if tag == 'equal':
            html_parts.append(f'''
            <tr>
                <td class="diff-header">{row_num}</td>
                <td class="original-cell equal">{text1[i1:i2]}</td>
                <td class="modified-cell equal">{text2[j1:j2]}</td>
            </tr>
            ''')
        elif tag == 'replace':
            html_parts.append(f'''
            <tr>
                <td class="diff-header">{row_num}</td>
                <td class="original-cell replace-original">{text1[i1:i2]}</td>
                <td class="modified-cell replace-modified">{text2[j1:j2]}</td>
            </tr>
            ''')
        elif tag == 'delete':
            html_parts.append(f'''
            <tr>
                <td class="diff-header">{row_num}</td>
                <td class="original-cell delete">{text1[i1:i2]}</td>
                <td class="modified-cell"></td>
            </tr>
            ''')
        elif tag == 'insert':
            html_parts.append(f'''
            <tr>
                <td class="diff-header">{row_num}</td>
                <td class="original-cell"></td>
                <td class="modified-cell insert">{text2[j1:j2]}</td>
            </tr>
            ''')

    # Close the table
    html_parts.append('</table>')

    # Add legend
    html_parts.append('''
    <table class="legend-table">
        <tr>
            <th class="legend-header" colspan="2">Legends</th>
        </tr>
        <tr>
            <td class="legend-cell" style="width: 100px;">Added</td>
            <td class="legend-added">Added text appears like this</td>
        </tr>
        <tr>
            <td class="legend-cell">Deleted</td>
            <td class="legend-deleted">Deleted text appears like this</td>
        </tr>
        <tr>
            <td class="legend-cell">Changed</td>
            <td class="legend-changed">Changed content is highlighted</td>
        </tr>
    </table>
    ''')

    # Combine all HTML parts
    complete_html = ''.join(html_parts)

    # Display the HTML
    st.components.v1.html(complete_html, height=600, scrolling=True)

    # Count changes for summary
    added = sum(1 for tag, _, _, j1, j2 in opcodes if tag == 'insert')
    deleted = sum(1 for tag, i1, i2, _, _ in opcodes if tag == 'delete')
    replaced = sum(1 for tag, i1, i2, j1, j2 in opcodes if tag == 'replace')

    # Display summary
    if added > 0 or deleted > 0 or replaced > 0:
        st.info(f"Summary: {added} additions, {deleted} deletions, {replaced} modifications")
    else:
        st.success("The documents are identical!")

    # Provide download option for the HTML report
    b64 = base64.b64encode(complete_html.encode()).decode()
    href = f'<a href="data:text/html;base64,{b64}" download="character_diff_report.html">Download HTML Comparison Report</a>'
    st.markdown(href, unsafe_allow_html=True)


def fuzzy_compare(text1, text2, threshold, unit_type, algorithm, chunk_size=None):
    """
    Compare two texts using fuzzy matching.

    Args:
        text1 (str): Original text
        text2 (str): Modified text
        threshold (float): Similarity threshold (0.0 to 1.0)
        unit_type (str): Type of text unit to compare (Sentence, Paragraph, Word Chunks)
        algorithm (str): Algorithm to use for similarity comparison
        chunk_size (int): Size of word chunks if unit_type is "Word Chunks"
    """
    st.subheader("Fuzzy Matching Comparison")

    # Break texts into units based on the selected unit type
    if unit_type == "Sentence":
        # Simple sentence splitting - could be improved with NLP
        units1 = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text1) if s.strip()]
        units2 = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text2) if s.strip()]
        unit_name = "Sentence"
    elif unit_type == "Paragraph":
        # Split by double newlines or multiple newlines
        units1 = [p.strip() for p in re.split(r'\n\s*\n', text1) if p.strip()]
        units2 = [p.strip() for p in re.split(r'\n\s*\n', text2) if p.strip()]
        unit_name = "Paragraph"
    else:  # Word Chunks
        # Split by words and then group into chunks
        words1 = text1.split()
        words2 = text2.split()
        units1 = [' '.join(words1[i:i + chunk_size]) for i in range(0, len(words1), chunk_size)]
        units2 = [' '.join(words2[i:i + chunk_size]) for i in range(0, len(words2), chunk_size)]
        unit_name = f"Chunk ({chunk_size} words)"

    # Compute similarity matrix
    similarities = []

    # Progress bar for long documents
    progress_bar = st.progress(0)
    progress_text = st.empty()
    progress_text.text(f"Computing similarities between {len(units1)} and {len(units2)} units...")

    # Different similarity algorithms
    if algorithm == "Cosine Similarity (TF-IDF)":
        # Use TF-IDF vectorizer for text segments
        vectorizer = TfidfVectorizer(lowercase=True, ngram_range=(1, 2),
                                     min_df=1, stop_words='english')

        # We need at least 2 units for TF-IDF to work
        all_units = units1 + units2
        if len(all_units) < 2:
            all_units.append("")  # Add an empty document

        # Create TF-IDF matrix
        try:
            tfidf_matrix = vectorizer.fit_transform(all_units)

            # Separate matrices for original and modified documents
            tfidf_matrix1 = tfidf_matrix[:len(units1)]
            tfidf_matrix2 = tfidf_matrix[len(units1):]

            # Compute cosine similarity between each unit
            for i, unit1 in enumerate(units1):
                for j, unit2 in enumerate(units2):
                    # Calculate using sklearn's cosine_similarity
                    if i < tfidf_matrix1.shape[0] and j < tfidf_matrix2.shape[0]:
                        sim = cosine_similarity(
                            tfidf_matrix1[i:i + 1], tfidf_matrix2[j:j + 1]
                        )[0][0]
                    else:
                        # Fallback if TF-IDF failed
                        sim = difflib.SequenceMatcher(None, unit1, unit2).ratio()

                    similarities.append((i, j, sim, unit1, unit2))

                # Update progress
                progress = min(0.9, (i + 1) / len(units1))
                progress_bar.progress(progress)
                progress_text.text(f"Computing similarities: {i + 1}/{len(units1)} units processed...")
        except Exception as e:
            st.warning(f"TF-IDF calculation error: {e}. Falling back to sequence matching.")
            # Fallback to sequence matcher
            for i, unit1 in enumerate(units1):
                for j, unit2 in enumerate(units2):
                    sim = difflib.SequenceMatcher(None, unit1, unit2).ratio()
                    similarities.append((i, j, sim, unit1, unit2))

                # Update progress
                progress = min(0.9, (i + 1) / len(units1))
                progress_bar.progress(progress)

    elif algorithm == "Jaccard Similarity":
        # Jaccard similarity (set-based)
        for i, unit1 in enumerate(units1):
            for j, unit2 in enumerate(units2):
                # Convert to sets of words
                set1 = set(unit1.lower().split())
                set2 = set(unit2.lower().split())

                # Handle empty sets
                if not set1 and not set2:
                    sim = 1.0  # Both empty = identical
                elif not set1 or not set2:
                    sim = 0.0  # One empty = completely different
                else:
                    # Jaccard similarity: intersection size / union size
                    sim = len(set1.intersection(set2)) / len(set1.union(set2))

                similarities.append((i, j, sim, unit1, unit2))

            # Update progress
            progress = min(0.9, (i + 1) / len(units1))
            progress_bar.progress(progress)
            progress_text.text(f"Computing similarities: {i + 1}/{len(units1)} units processed...")

    else:  # Levenshtein Distance
        for i, unit1 in enumerate(units1):
            for j, unit2 in enumerate(units2):
                # Use Python's difflib sequence matcher which implements a
                # variation of Levenshtein distance
                sim = difflib.SequenceMatcher(None, unit1, unit2).ratio()
                similarities.append((i, j, sim, unit1, unit2))

            # Update progress
            progress = min(0.9, (i + 1) / len(units1))
            progress_bar.progress(progress)
            progress_text.text(f"Computing similarities: {i + 1}/{len(units1)} units processed...")

    # Create the HTML output
    progress_bar.progress(0.95)
    progress_text.text("Generating visualization...")

    html_parts = []
    html_parts.append(f'''
    <style>
        body {{ 
            font-family: monospace;
            margin: 20px;
            background-color: #1e1e1e; 
            color: white;
        }}
        table.fuzzy-diff {{ 
            font-family: monospace; 
            font-size: 16px; 
            border: 1px solid #444; 
            border-collapse: collapse; 
            width: 100%;
            margin-bottom: 20px;
        }}
        th {{ 
            background-color: #2d2d2d; 
            padding: 8px; 
            text-align: center; 
            border: 1px solid #444;
            color: white;
        }}
        .unit-col {{
            width: 45%;
        }}
        .idx-col {{
            width: 5%;
            text-align: right;
            background-color: #2d2d2d;
        }}
        .sim-col {{
            width: 5%;
            text-align: center;
        }}
        td {{ 
            padding: 8px; 
            border: 1px solid #444;
            vertical-align: top;
        }}
        tr {{
            background-color: #1e1e1e;
        }}
        tr:nth-child(even) {{
            background-color: #2d2d2d;
        }}
        .high-match {{
            background-color: #a6f3a6;
            color: black;
        }}
        .medium-match {{
            background-color: #ffff77;
            color: black;
        }}
        .low-match {{
            background-color: #ffaaaa;
            color: black;
        }}
        .no-match {{
            color: #999;
        }}
        .match-percent {{
            font-weight: bold;
        }}
        /* Scrollbar styling */
        ::-webkit-scrollbar {{
            width: 12px;
            height: 12px;
        }}
        ::-webkit-scrollbar-track {{
            background: #2d2d2d;
        }}
        ::-webkit-scrollbar-thumb {{
            background: #555;
            border-radius: 6px;
        }}
        ::-webkit-scrollbar-thumb:hover {{
            background: #777;
        }}
        /* Legend styling */
        .legend-table {{
            background-color: #2d2d2d;
            color: white;
            border: 1px solid #444;
            margin-top: 20px;
            width: 100%;
        }}
        .legend-header {{
            background-color: #2d2d2d;
            color: white;
            padding: 8px;
            border: 1px solid #444;
            text-align: center;
        }}
        .legend-cell {{
            padding: 8px;
            border: 1px solid #444;
        }}
        .high-match-legend {{
            background-color: #a6f3a6;
            color: black;
            padding: 8px;
            text-align: center;
        }}
        .medium-match-legend {{
            background-color: #ffff77;
            color: black;
            padding: 8px;
            text-align: center;
        }}
        .low-match-legend {{
            background-color: #ffaaaa;
            color: black;
            padding: 8px;
            text-align: center;
        }}
    </style>
    ''')

    # Sort by similarity score in descending order
    similarities.sort(key=lambda x: x[2], reverse=True)

    # Filter by threshold
    matches = [s for s in similarities if s[2] >= threshold]

    # Create a table header
    html_parts.append(f'''
    <h2>Fuzzy Matching Results (Threshold: {threshold * 100:.0f}%)</h2>
    <table class="fuzzy-diff">
        <tr>
            <th class="idx-col">ID</th>
            <th class="unit-col">Original {unit_name}</th>
            <th class="idx-col">ID</th>
            <th class="unit-col">Modified {unit_name}</th>
            <th class="sim-col">Similarity</th>
        </tr>
    ''')

    # Add table rows for matches
    for idx, (i, j, sim, unit1, unit2) in enumerate(matches):
        # Determine match class based on similarity
        if sim >= 0.9:
            match_class = "high-match"
        elif sim >= 0.75:
            match_class = "medium-match"
        else:
            match_class = "low-match"

        # Format units with HTML escaping
        unit1_safe = unit1.replace("<", "&lt;").replace(">", "&gt;")
        unit2_safe = unit2.replace("<", "&lt;").replace(">", "&gt;")

        html_parts.append(f'''
        <tr>
            <td class="idx-col">{i + 1}</td>
            <td class="unit-col">{unit1_safe}</td>
            <td class="idx-col">{j + 1}</td>
            <td class="unit-col">{unit2_safe}</td>
            <td class="sim-col {match_class}"><span class="match-percent">{sim * 100:.1f}%</span></td>
        </tr>
        ''')

    # If no matches found
    if not matches:
        html_parts.append(f'''
        <tr>
            <td colspan="5" style="text-align: center;">
                No matches found above the similarity threshold of {threshold * 100:.0f}%.
            </td>
        </tr>
        ''')

    # Close the main table
    html_parts.append('</table>')

    # Add legend
    html_parts.append('''
    <table class="legend-table">
        <tr>
            <th class="legend-header" colspan="2">Similarity Legend</th>
        </tr>
        <tr>
            <td class="legend-cell">High Similarity (≥90%)</td>
            <td class="high-match-legend">Nearly identical content</td>
        </tr>
        <tr>
            <td class="legend-cell">Medium Similarity (75-89%)</td>
            <td class="medium-match-legend">Similar content with moderate changes</td>
        </tr>
        <tr>
            <td class="legend-cell">Low Similarity (Threshold-74%)</td>
            <td class="low-match-legend">Significant differences but still related</td>
        </tr>
    </table>
    ''')

    # Add unit summary
    html_parts.append(f'''
    <div style="margin-top: 20px; padding: 10px; background-color: #2d2d2d; border: 1px solid #444;">
        <h3>Summary</h3>
        <p>Original text: {len(units1)} {unit_name}s</p>
        <p>Modified text: {len(units2)} {unit_name}s</p>
        <p>Matches above threshold: {len(matches)}</p>
        <p>Algorithm: {algorithm}</p>
    </div>
    ''')

    # Join all HTML parts
    complete_html = ''.join(html_parts)

    # Clear progress indicators
    progress_bar.empty()
    progress_text.empty()

    # Display the HTML
    st.components.v1.html(complete_html, height=600, scrolling=True)

    # Provide download option for the HTML report
    b64 = base64.b64encode(complete_html.encode()).decode()
    href = f'<a href="data:text/html;base64,{b64}" download="fuzzy_comparison_report.html">Download HTML Comparison Report</a>'
    st.markdown(href, unsafe_allow_html=True)


# Only run this if the script is run directly
if __name__ == "__main__":
    # This isn't needed in a multi-page app, but helpful for direct execution
    st.set_page_config(page_title="Document Comparison Tool", layout="wide")
    show_page()
