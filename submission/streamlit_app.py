#!/usr/bin/env python3
"""
Streamlit UI for NovaTech Knowledge Base Q&A Agent

Features:
- Query interface
- Token usage tracking
- Cache status and management
- Response display with sources
"""

import streamlit as st
import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from rag_system import RAGSystem
from rag_system.cache import clear_cache, get_cache_stats, normalize_query

# Page config
st.set_page_config(
    page_title="NovaTech KB Q&A Agent",
    page_icon="📚",
    layout="wide",
)

# Initialize session state
if "rag_system" not in st.session_state:
    with st.spinner("Loading knowledge base..."):
        kb_path = str(Path(__file__).parent.parent / "novatech-kb")
        st.session_state.rag_system = RAGSystem(kb_path)
        st.success("Knowledge base loaded!")

if "query_history" not in st.session_state:
    st.session_state.query_history = []

if "total_tokens" not in st.session_state:
    st.session_state.total_tokens = {"prompt": 0, "completion": 0, "total": 0}

if "pending_query" not in st.session_state:
    st.session_state.pending_query = None

if "auto_submit" not in st.session_state:
    st.session_state.auto_submit = False

if "current_query" not in st.session_state:
    st.session_state.current_query = ""


# Sidebar with better spacing
with st.sidebar:
    st.header("📊 Statistics")
    st.markdown("")  # Add spacing
    
    # Cache stats
    cache_stats = get_cache_stats()
    st.subheader("💾 Cache Status")
    st.metric("Query Cache", cache_stats["query_cache_size"])
    st.metric("Embedding Cache", cache_stats["embedding_cache_size"])
    st.metric("Response Cache", cache_stats["response_cache_size"])
    st.markdown("")  # Add spacing
    
    # Token usage stats
    st.subheader("💰 Token Usage (Session)")
    st.metric("Prompt Tokens", f"{st.session_state.total_tokens['prompt']:,}")
    st.metric("Completion Tokens", f"{st.session_state.total_tokens['completion']:,}")
    st.metric("Total Tokens", f"{st.session_state.total_tokens['total']:,}")
    
    # Cost estimation (approximate)
    prompt_cost = st.session_state.total_tokens['prompt'] / 1_000_000 * 2.50  # gpt-4o pricing
    completion_cost = st.session_state.total_tokens['completion'] / 1_000_000 * 10.00
    total_cost = prompt_cost + completion_cost
    st.metric("Estimated Cost", f"${total_cost:.4f}")
    st.markdown("")  # Add spacing
    
    st.divider()
    st.markdown("")  # Add spacing
    
    # Cache management
    st.subheader("⚙️ Cache Management")
    if st.button("🗑️ Clear Cache", type="secondary", use_container_width=True):
        clear_cache()
        st.success("Cache cleared!")
        st.rerun()
    st.markdown("")  # Add spacing
    
    st.divider()
    st.markdown("")  # Add spacing
    
    # Query history
    st.subheader("📜 Query History")
    if st.session_state.query_history:
        for i, q in enumerate(reversed(st.session_state.query_history[-10:]), 1):
            st.markdown(f"**{i}.** {q[:50]}{'...' if len(q) > 50 else ''}")
            st.markdown("")  # Add spacing between items
    else:
        st.text("No queries yet")

# Main content
st.title("📚 NovaTech Knowledge Base Q&A Agent")
st.markdown("Ask questions about company policies, procedures, and documentation.")
st.markdown("")  # Add spacing

# Query input section with better spacing
query_container = st.container()
with query_container:
    # Handle pending query from example buttons
    # If pending_query is set, clear the widget's session state so it uses the new value
    if st.session_state.pending_query:
        # Clear existing widget state so it will use the new value from pending_query
        if "query_input" in st.session_state:
            del st.session_state.query_input
        widget_value = st.session_state.pending_query
        st.session_state.current_query = st.session_state.pending_query
    else:
        # Use current_query or empty string as default
        widget_value = st.session_state.current_query if st.session_state.current_query else ""
    
    # Render the text input widget
    # When pending_query is set and we cleared query_input, widget will use value parameter
    query = st.text_input(
        "Enter your question:",
        value=widget_value,
        placeholder="e.g., How many weeks of paid parental leave does a primary caregiver receive?",
        key="query_input",
        label_visibility="visible"
    )
    
    # Update current_query with the widget value
    st.session_state.current_query = query
    
    st.markdown("")  # Add spacing
    
    col1, col2 = st.columns([1, 5])
    with col1:
        submit_button = st.button("🔍 Search", type="primary", use_container_width=True)
    with col2:
        st.write("")  # Empty space for alignment

# Process query (either from button click or auto-submit from example)
# Use query from widget (which should already have pending_query value if set)
query_to_process = query
if st.session_state.auto_submit and st.session_state.pending_query:
    # If auto-submit and pending_query exists, use pending_query
    # (widget should already have this value from above)
    query_to_process = st.session_state.pending_query

should_process = (submit_button and query_to_process) or (st.session_state.auto_submit and query_to_process)
if should_process:
    # Clear auto_submit flag and pending_query after processing
    if st.session_state.auto_submit:
        st.session_state.auto_submit = False
        st.session_state.pending_query = None
    with st.spinner("Searching knowledge base..."):
        result = st.session_state.rag_system.query(query_to_process)
        
        # Update token usage
        if "token_usage" in result:
            token_usage = result["token_usage"]
            st.session_state.total_tokens["prompt"] += token_usage.get("prompt_tokens", 0)
            st.session_state.total_tokens["completion"] += token_usage.get("completion_tokens", 0)
            st.session_state.total_tokens["total"] += token_usage.get("total_tokens", 0)
        
        # Add to history
        st.session_state.query_history.append(query_to_process)
        
        # Display results with better spacing
        st.markdown("")  # Add spacing before results
        st.divider()
        st.markdown("")  # Add spacing after divider
        
        # Cache status
        cache_hit = result.get("cache_hit")
        cache_container = st.container()
        with cache_container:
            if cache_hit:
                st.success(f"✅ **Cache Hit**: {cache_hit}")
            else:
                st.info("🔄 **Cache Miss**: New query processed")
        st.markdown("")  # Add spacing
        
        # Answer section with better formatting
        answer_container = st.container()
        with answer_container:
            st.subheader("📝 Answer")
            st.markdown("")  # Add spacing
            # Use markdown for better formatting
            st.markdown(f'<div style="line-height: 1.6; font-size: 1.05em;">{result["answer"]}</div>', unsafe_allow_html=True)
            st.markdown("")  # Add spacing
        
        # Confidence with better spacing
        confidence_container = st.container()
        with confidence_container:
            confidence = result.get("confidence", 0.0)
            col1, col2 = st.columns([3, 1])
            with col1:
                st.progress(confidence, text=f"**Confidence**: {confidence:.1%}")
            with col2:
                st.write("")  # Empty for alignment
        st.markdown("")  # Add spacing
        
        # Sources with explicit details
        sources = result.get("sources", [])
        explicit_sources = result.get("explicit_sources", [])
        
        if sources:
            st.subheader("📚 Sources")
            st.markdown("")  # Add spacing
            
            # Use explicit sources if available, otherwise fall back to simple list
            if explicit_sources:
                for i, source_info in enumerate(explicit_sources, 1):
                    with st.container():
                        # Source path (bold, larger)
                        path = source_info.get("path", "")
                        sections = source_info.get("sections", [])
                        chunk_ids = source_info.get("chunk_ids", [])
                        chunk_count = source_info.get("chunk_count", 0)
                        avg_relevance = source_info.get("avg_relevance", 0.0)
                        
                        # Format source display with better styling
                        st.markdown(f"**{i}. {path}**")
                        
                        # Add section information with indentation
                        if sections:
                            for section in sections:
                                if section:
                                    st.markdown(f"   📍 **Section:** `{section}`")
                        
                        # Add chunk information
                        if chunk_ids:
                            chunk_text = ", ".join(chunk_ids)
                            st.markdown(f"   🔢 **Chunks:** {chunk_text} ({chunk_count} chunk{'s' if chunk_count > 1 else ''})")
                        
                        # Add relevance
                        if avg_relevance > 0:
                            st.markdown(f"   ⭐ **Relevance:** {avg_relevance:.1%}")
                        
                        st.markdown("")  # Add spacing between sources
            else:
                # Fallback to simple list
                for i, source in enumerate(sources, 1):
                    st.markdown(f"**{i}.** `{source}`")
                    st.markdown("")  # Add spacing
        
        st.markdown("")  # Add spacing before token usage
        
        # Token usage for this query with better formatting
        if "token_usage" in result:
            st.subheader("💰 Token Usage (This Query)")
            st.markdown("")  # Add spacing
            token_usage = result["token_usage"]
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Prompt Tokens", f"{token_usage.get('prompt_tokens', 0):,}")
            with col2:
                st.metric("Completion Tokens", f"{token_usage.get('completion_tokens', 0):,}")
            with col3:
                st.metric("Total Tokens", f"{token_usage.get('total_tokens', 0):,}")
            st.markdown("")  # Add spacing
        
        # Expandable details with spacing
        st.markdown("")  # Add spacing
        with st.expander("📋 Full Response Details (JSON)"):
            st.json(result)

# Example questions with better spacing
st.markdown("")  # Add spacing
st.divider()
st.markdown("")  # Add spacing
st.subheader("💡 Example Questions")
st.markdown("")  # Add spacing

example_questions = [
    "How many weeks of paid parental leave does a primary caregiver receive?",
    "What is the annual learning and development budget for employees?",
    "What is the minimum password length required for NovaTech accounts?",
    "What is the home office stipend amount for remote employees?",
    "What is the standard vesting schedule for equity grants at NovaTech?",
]

cols = st.columns(len(example_questions))
for i, example_q in enumerate(example_questions):
    with cols[i]:
        if st.button(example_q[:40] + "...", key=f"example_{i}", use_container_width=True):
            # Set the query directly in session state and trigger search
            st.session_state.pending_query = example_q
            st.session_state.auto_submit = True
            st.rerun()

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
        <p>NovaTech Knowledge Base Q&A Agent | Built for AI Agents Hackathon</p>
    </div>
    """,
    unsafe_allow_html=True
)
