import streamlit as st

def apply_custom_css():
    """Apply custom CSS styling for the professional dark theme"""
    
    custom_css = """
    <style>
    /* Global Styles */
    .stApp {
        background-color: #1E1E1E;
        color: #FFFFFF;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background-color: #2D2D30;
    }
    
    /* Main Content Area */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #FFFFFF;
        font-family: 'Roboto', sans-serif;
    }
    
    h1 {
        border-bottom: 2px solid #00D4AA;
        padding-bottom: 10px;
    }
    
    /* Metrics Styling */
    [data-testid="metric-container"] {
        background-color: #2D2D30;
        border: 1px solid #00D4AA;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0, 212, 170, 0.1);
    }
    
    [data-testid="metric-container"] > div {
        color: #FFFFFF;
    }
    
    /* Button Styling */
    .stButton > button {
        background-color: #00D4AA;
        color: #1E1E1E;
        border: none;
        border-radius: 6px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background-color: #00B89A;
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(0, 212, 170, 0.3);
    }
    
    /* Input Styling */
    .stTextInput > div > div > input {
        background-color: #2D2D30;
        color: #FFFFFF;
        border: 1px solid #00D4AA;
        border-radius: 6px;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #00B89A;
        box-shadow: 0 0 0 2px rgba(0, 212, 170, 0.2);
    }
    
    /* Selectbox Styling */
    .stSelectbox > div > div > select {
        background-color: #2D2D30;
        color: #FFFFFF;
        border: 1px solid #00D4AA;
        border-radius: 6px;
    }
    
    /* DataFrame Styling */
    .stDataFrame {
        background-color: #2D2D30;
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Success Messages */
    .stSuccess {
        background-color: rgba(76, 175, 80, 0.1);
        border: 1px solid #4CAF50;
        color: #4CAF50;
    }
    
    /* Error Messages */
    .stError {
        background-color: rgba(244, 67, 54, 0.1);
        border: 1px solid #F44336;
        color: #F44336;
    }
    
    /* Warning Messages */
    .stWarning {
        background-color: rgba(255, 193, 7, 0.1);
        border: 1px solid #FFC107;
        color: #FFC107;
    }
    
    /* Info Messages */
    .stInfo {
        background-color: rgba(0, 212, 170, 0.1);
        border: 1px solid #00D4AA;
        color: #00D4AA;
    }
    
    /* Download Button */
    .stDownloadButton > button {
        background-color: #2D2D30;
        color: #00D4AA;
        border: 1px solid #00D4AA;
        border-radius: 6px;
        transition: all 0.3s ease;
    }
    
    .stDownloadButton > button:hover {
        background-color: #00D4AA;
        color: #1E1E1E;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-top-color: #00D4AA;
    }
    
    /* Sidebar Button */
    .css-1d391kg .stButton > button {
        width: 100%;
        margin-top: 1rem;
    }
    
    /* Chart Container */
    .js-plotly-plot {
        background-color: #1E1E1E !important;
    }
    
    /* Custom Welcome Section */
    .welcome-section {
        text-align: center;
        padding: 3rem 1rem;
        background: linear-gradient(135deg, #2D2D30 0%, #1E1E1E 100%);
        border-radius: 12px;
        margin: 2rem 0;
        border: 1px solid #00D4AA;
    }
    
    /* Hover Effects */
    [data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0, 212, 170, 0.2);
        transition: all 0.3s ease;
    }
    
    /* Scrollbar Styling */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #2D2D30;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #00D4AA;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #00B89A;
    }
    
    /* Table Headers */
    .stDataFrame table thead th {
        background-color: #00D4AA !important;
        color: #1E1E1E !important;
        font-weight: 600;
    }
    
    /* Table Rows */
    .stDataFrame table tbody tr:nth-child(even) {
        background-color: #2D2D30;
    }
    
    .stDataFrame table tbody tr:hover {
        background-color: rgba(0, 212, 170, 0.1);
    }
    
    /* Loading Animation */
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    .loading {
        animation: pulse 1.5s ease-in-out infinite;
    }
    </style>
    """
    
    st.markdown(custom_css, unsafe_allow_html=True)

def get_color_scheme():
    """Return the color scheme dictionary for use in other components"""
    return {
        'primary': '#1E1E1E',
        'secondary': '#2D2D30',
        'accent': '#00D4AA',
        'text': '#FFFFFF',
        'secondary_text': '#CCCCCC',
        'success': '#4CAF50',
        'error': '#F44336'
    }
