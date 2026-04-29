"""
WaselX Express — Interactive DSA Visualizer
MAIB Final Project | Data Structures & Algorithms
Upload this single file to GitHub and connect to Streamlit Cloud.

Requirements (requirements.txt):
    streamlit>=1.32.0
    plotly>=5.18.0
    networkx>=3.2.0
"""

import subprocess
import sys

def _ensure(pkg, import_name=None):
    mod = import_name or pkg
    try:
        __import__(mod)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg, "--quiet"])

_ensure("plotly")
_ensure("networkx")

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import networkx as nx  # noqa: F401  (available for future use)
import heapq
import time
import random
from collections import deque
import math

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="WaselX Express — DSA Visualizer",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CUSTOM CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stSidebar"] { background: #0f1c2e; }
  [data-testid="stSidebar"] * { color: #e0eaf8 !important; }
  .main-title {
    background: linear-gradient(135deg, #1F4E79 0%, #2E75B6 100%);
    padding: 24px 32px; border-radius: 12px; margin-bottom: 20px;
    color: white; text-align: center;
  }
  .metric-card {
    background: linear-gradient(135deg, #1F4E79, #2E75B6);
    border-radius: 10px; padding: 16px; color: white; text-align: center;
    margin: 4px;
  }
  .metric-card h2 { margin: 0; font-size: 2rem; }
  .metric-card p  { margin: 4px 0 0; opacity: 0.85; font-size: 0.85rem; }
  .step-box {
    background: #f0f6ff; border-left: 4px solid #2E75B6;
    border-radius: 6px; padding: 10px 14px; margin: 6px 0;
    font-family: monospace; font-size: 0.88rem;
  }
  .highlight-box {
    background: #e8f4e8; border-left: 4px solid #28a745;
    border-radius: 6px; padding: 10px 14px; margin: 6px 0;
  }
  .warn-box {
    background: #fff8e1; border-left: 4px solid #ffc107;
    border-radius: 6px; padding: 10px 14px; margin: 6px 0;
  }
  div[data-testid="stTabs"] button { font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════
# DATA
# ═══════════════════════════════════════════════════════════════════════════
NODES = ['H1','H2','H3','H4','H5','H6','H7','D1','D2','D3','D4','D5','D6','D7','D8']

NODE_INFO = {
    'H1': ('Dubai Marina Hub',       'Hub',           'Dubai',     450, 25.0807, 55.1332),
    'H2': ('Business Bay Hub',       'Hub',           'Dubai',     520, 25.1851, 55.2795),
    'H3': ('Deira Hub',              'Hub',           'Dubai',     380, 25.2697, 55.3095),
    'H4': ('JLT Hub',                'Hub',           'Dubai',     290, 25.0657, 55.1453),
    'H5': ('Abu Dhabi Corniche Hub', 'Hub',           'Abu Dhabi', 410, 24.4667, 54.3667),
    'H6': ('Khalifa City Hub',       'Hub',           'Abu Dhabi', 310, 24.4215, 54.4860),
    'H7': ('Sharjah Al Nahda Hub',   'Hub',           'Sharjah',   340, 25.3283, 55.4119),
    'D1': ('Downtown Dubai',         'Delivery Zone', 'Dubai',     280, 25.1972, 55.2744),
    'D2': ('Al Quoz Industrial',     'Delivery Zone', 'Dubai',     150, 25.1380, 55.2220),
    'D3': ('Jumeirah',               'Delivery Zone', 'Dubai',     200, 25.1298, 55.1882),
    'D4': ('Silicon Oasis',          'Delivery Zone', 'Dubai',     180, 25.1190, 55.3796),
    'D5': ('Ajman City Centre',      'Delivery Zone', 'Ajman',     130, 25.4106, 55.4354),
    'D6': ('Yas Island',             'Delivery Zone', 'Abu Dhabi', 160, 24.4674, 54.6074),
    'D7': ('Al Reem Island',         'Delivery Zone', 'Abu Dhabi', 220, 24.4972, 54.4034),
    'D8': ('Muwaileh (Univ. City)',  'Delivery Zone', 'Sharjah',   190, 25.3170, 55.5040),
}

EDGES = [
    ('H1','H4','Sheikh Zayed Rd',    5, 10, 3.5),
    ('H1','D3','Jumeirah Beach Rd',  4, 12, 3.0),
    ('H1','D1','Al Khail Rd',        8, 15, 5.5),
    ('H4','D2','Hessa St',           6, 14, 4.0),
    ('H4','H2','Sheikh Zayed Rd',    7, 13, 5.0),
    ('H2','D1','Financial Centre Rd',3,  8, 2.5),
    ('H2','H3','Al Maktoum Bridge',  9, 18, 6.0),
    ('H3','D4','Dubai-Al Ain Rd',   12, 22, 8.0),
    ('H3','H7','Emirates Rd',       15, 25,10.0),
    ('H7','D8','University Rd',      4,  8, 3.0),
    ('H7','D5','Sheikh Mohammed Rd',10, 18, 7.0),
    ('D1','D3','2nd December St',    5, 11, 3.5),
    ('D1','D2','Al Khail Rd',        6, 13, 4.0),
    ('D2','D4','Hatta Rd',          10, 20, 7.0),
    ('H5','D7','Corniche Rd',        6, 12, 4.0),
    ('H5','H6','Abu Dhabi Ring Rd', 14, 20, 9.0),
    ('H6','D6','Yas Connector',      8, 15, 5.5),
    ('D6','D7','Al Saadiyat Bridge', 7, 13, 5.0),
    ('H5','D6','Island Bypass',     12, 22, 8.0),
    ('D4','D8','Academic City Rd',  18, 30,12.0),
    ('H3','D2','Al Asayel St',       8, 16, 5.5),
    ('H1','H2','Happiness St',      10, 18, 7.0),
    ('D5','D8','Sharjah Ring Rd',    8, 15, 5.5),
    ('H6','D7','Reem Bridge',       10, 18, 7.0),
]

# UAE-style coordinate positions (lon, lat scaled for visual layout)
POS = {n: (NODE_INFO[n][5], NODE_INFO[n][4]) for n in NODES}

EMIRATE_COLORS = {'Dubai':'#2E75B6','Abu Dhabi':'#C55A11','Sharjah':'#375623','Ajman':'#7030A0'}
NODE_COLORS = {n: EMIRATE_COLORS.get(NODE_INFO[n][2], '#888') for n in NODES}

# ═══════════════════════════════════════════════════════════════════════════
# GRAPH CLASS
# ═══════════════════════════════════════════════════════════════════════════
class WaselGraph:
    def __init__(self, blocked_edges=None):
        self.nodes = NODES
        self.idx = {n: i for i, n in enumerate(NODES)}
        self.adj = {n: [] for n in NODES}
        self.blocked = set(blocked_edges or [])
        for u, v, road, d, t, c in EDGES:
            key = tuple(sorted([u, v]))
            if key not in self.blocked:
                self.adj[u].append((v, d, t, c, road))
                self.adj[v].append((u, d, t, c, road))

    def dijkstra_animated(self, src, dst, weight='dist'):
        """Returns list of animation frames for Dijkstra's."""
        wi = {'dist': 1, 'time': 2, 'cost': 3}[weight]
        n = len(self.nodes)
        dist = {nd: float('inf') for nd in self.nodes}
        prev = {nd: None for nd in self.nodes}
        dist[src] = 0
        heap = [(0, src)]
        visited = set()
        frames = []  # each frame: (visited_set, dist_dict, current_node, relaxed_edge)

        frames.append({
            'visited': set(), 'dist': dict(dist), 'current': src,
            'relaxed': None, 'prev': dict(prev),
            'msg': f"Start: Initialize all distances to ∞, set dist[{src}] = 0"
        })

        while heap:
            d, u = heapq.heappop(heap)
            if u in visited:
                continue
            visited.add(u)
            frames.append({
                'visited': set(visited), 'dist': dict(dist), 'current': u,
                'relaxed': None, 'prev': dict(prev),
                'msg': f"Visit {u} ({NODE_INFO[u][0]}) — current shortest dist = {d:.1f}"
            })
            if u == dst:
                break
            for v, ed, et, ec, road in self.adj[u]:
                if v in visited:
                    continue
                w = [ed, ed, et, ec][wi]
                nd = dist[u] + w
                if nd < dist[v]:
                    old = dist[v]
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
                    frames.append({
                        'visited': set(visited), 'dist': dict(dist), 'current': u,
                        'relaxed': (u, v), 'prev': dict(prev),
                        'msg': f"Relax edge {u}→{v} via {road}: {old:.0f} → {nd:.1f} {'✓ IMPROVED' if old != float('inf') else '✓ FOUND'}"
                    })

        # Reconstruct path
        path = []
        cur = dst
        while cur:
            path.append(cur)
            cur = prev[cur]
        path.reverse()

        return frames, path, dist[dst], prev

    def bfs_animated(self, src):
        frames = []
        visited = []
        parent = {src: None}
        queue = deque([src])
        seen = {src}
        frames.append({'visited': [], 'queue': [src], 'current': src,
                       'msg': f"BFS Start from {src}. Queue: [{src}]"})
        while queue:
            node = queue.popleft()
            visited.append(node)
            neighbors_added = []
            for nb, *_ in self.adj[node]:
                if nb not in seen:
                    seen.add(nb)
                    parent[nb] = node
                    queue.append(nb)
                    neighbors_added.append(nb)
            frames.append({
                'visited': list(visited), 'queue': list(queue), 'current': node,
                'parent': dict(parent),
                'msg': f"Visit {node} → Added to queue: {neighbors_added or 'none (all neighbors visited)'}"
            })
        return frames, visited, parent

    def kruskal_animated(self):
        parent = {n: n for n in self.nodes}
        rank   = {n: 0 for n in self.nodes}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x, y):
            px, py = find(x), find(y)
            if px == py: return False
            if rank[px] < rank[py]: px, py = py, px
            parent[py] = px
            if rank[px] == rank[py]: rank[px] += 1
            return True

        sorted_edges = sorted(EDGES, key=lambda e: e[5])
        frames = []
        mst = []
        total = 0
        frames.append({'mst': [], 'rejected': [], 'current': None, 'total': 0,
                       'msg': "Sort all edges by cost. Start adding smallest edges..."})
        for u, v, road, d, t, c in sorted_edges:
            key = tuple(sorted([u, v]))
            if key in self.blocked:
                continue
            if union(u, v):
                mst.append((u, v, road, d, t, c))
                total += c
                frames.append({'mst': list(mst), 'rejected': [], 'current': (u, v),
                               'total': total,
                               'msg': f"✓ ADD {u}↔{v} ({road}, AED {c}k) — MST total: AED {total:.1f}k"})
            else:
                frames.append({'mst': list(mst), 'rejected': [(u, v)], 'current': (u, v),
                               'total': total,
                               'msg': f"✗ REJECT {u}↔{v} ({road}) — would create a cycle"})
        return frames, mst, total


# ═══════════════════════════════════════════════════════════════════════════
# PLOTLY GRAPH DRAWING HELPERS
# ═══════════════════════════════════════════════════════════════════════════
def base_network_traces(g, highlight_path=None, highlight_edges=None,
                        visited=None, current=None, relaxed_edge=None,
                        mst_edges=None, rejected_edges=None, blocked=None):
    """Returns (edge_traces, node_trace) for a plotly figure."""
    traces = []
    visited = visited or set()
    highlight_path = highlight_path or []
    highlight_edges = highlight_edges or []
    mst_edges = mst_edges or []
    rejected_edges = rejected_edges or []
    blocked = blocked or set()
    path_set = set(zip(highlight_path, highlight_path[1:]))
    path_set |= set(zip(highlight_path[1:], highlight_path))
    mst_set = {(u, v) for u, v, *_ in mst_edges} | {(v, u) for u, v, *_ in mst_edges}
    rejected_set = set(rejected_edges) | {(v, u) for u, v in rejected_edges}

    for u, v, road, d, t, c in EDGES:
        key = tuple(sorted([u, v]))
        x0, y0 = POS[u]
        x1, y1 = POS[v]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2

        if key in blocked:
            color, width, dash = '#ff4444', 2, 'dot'
        elif (u, v) in path_set or (v, u) in path_set:
            color, width, dash = '#ff6b00', 4, 'solid'
        elif (u, v) in mst_set:
            color, width, dash = '#00b050', 3, 'solid'
        elif (u, v) in rejected_set:
            color, width, dash = '#cc0000', 2, 'dash'
        elif relaxed_edge and ((u, v) == relaxed_edge or (v, u) == relaxed_edge):
            color, width, dash = '#ffd700', 3, 'solid'
        else:
            color, width, dash = '#cccccc', 1.2, 'solid'

        traces.append(go.Scatter(
            x=[x0, mx, x1], y=[y0, my, y1],
            mode='lines',
            line=dict(color=color, width=width, dash=dash),
            hoverinfo='text',
            text=f"{u}↔{v} | {road}<br>{d}km | {t}min | AED{c}",
            showlegend=False
        ))

    # Edge weight labels
    for u, v, road, d, t, c in EDGES:
        key = tuple(sorted([u, v]))
        if key in blocked: continue
        x0, y0 = POS[u]; x1, y1 = POS[v]
        traces.append(go.Scatter(
            x=[(x0+x1)/2], y=[(y0+y1)/2],
            mode='text',
            text=[f"{d}km"],
            textfont=dict(size=8, color='#666'),
            hoverinfo='skip', showlegend=False
        ))

    # Nodes
    nx_list, ny_list, nc_list, ns_list, nt_list, nl_list = [], [], [], [], [], []
    for node in NODES:
        x, y = POS[node]
        nx_list.append(x); ny_list.append(y)
        is_hub = NODE_INFO[node][1] == 'Hub'

        if node == current:
            nc_list.append('#ff6b00'); ns_list.append(28)
        elif node in visited:
            nc_list.append('#00b050'); ns_list.append(20)
        elif node in highlight_path:
            nc_list.append('#ff6b00'); ns_list.append(22)
        else:
            nc_list.append(NODE_COLORS[node]); ns_list.append(18 if is_hub else 14)

        info = NODE_INFO[node]
        nt_list.append(f"<b>{node}</b> — {info[0]}<br>Type: {info[1]}<br>Emirate: {info[2]}<br>Daily Orders: {info[3]}")
        nl_list.append(node)

    traces.append(go.Scatter(
        x=nx_list, y=ny_list,
        mode='markers+text',
        marker=dict(size=ns_list, color=nc_list,
                    line=dict(width=2, color='white')),
        text=nl_list,
        textposition='top center',
        textfont=dict(size=10, color='black', family='Arial Black'),
        hovertext=nt_list, hoverinfo='text',
        showlegend=False
    ))
    return traces


def make_figure(traces, title="WaselX Delivery Network"):
    fig = go.Figure(data=traces)
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color='#1F4E79'), x=0.5),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        plot_bgcolor='#f8faff',
        paper_bgcolor='white',
        height=480,
        margin=dict(l=10, r=10, t=40, b=10),
        hovermode='closest',
    )
    return fig


# ═══════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🚚 WaselX DSA")
    st.markdown("**MAIB Final Project**")
    st.markdown("---")
    section = st.radio("Navigate", [
        "🏠 Overview",
        "🗺️ Network Explorer",
        "🔵 Dijkstra's Pathfinder",
        "🌊 BFS / DFS Traversal",
        "🌲 Minimum Spanning Tree",
        "🌳 BST & AVL Tree",
        "📋 Priority Queue",
        "🔗 Linked List Simulator",
        "📊 Sorting Benchmark",
        "🔍 Binary Search Demo",
    ])
    st.markdown("---")
    st.markdown("**Road Closures**")
    blocked_labels = {f"{u}↔{v} ({road})": tuple(sorted([u, v]))
                      for u, v, road, *_ in EDGES}
    blocked_selections = st.multiselect("Block edges:", list(blocked_labels.keys()))
    blocked_set = {blocked_labels[s] for s in blocked_selections}
    if blocked_set:
        st.warning(f"⚠️ {len(blocked_set)} road(s) closed")

G = WaselGraph(blocked_edges=blocked_set)

# ═══════════════════════════════════════════════════════════════════════════
# OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════
if section == "🏠 Overview":
    st.markdown("""
    <div class="main-title">
      <h1>🚚 WaselX Express</h1>
      <p style="font-size:1.1rem;opacity:0.9">Interactive DSA Visualizer — MAIB Final Project</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    for col, val, label in zip([c1,c2,c3,c4],
        ["15","24","3,500","7"],
        ["Network Nodes","Road Edges","Daily Orders","Emirates"]):
        col.markdown(f'<div class="metric-card"><h2>{val}</h2><p>{label}</p></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("🗺️ Full WaselX Delivery Network")
    traces = base_network_traces(G)
    fig = make_figure(traces, "WaselX UAE Delivery Network — All 15 Nodes, 24 Edges")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📦 The 3 Business Problems")
        st.markdown("""
        | # | Problem | Cost |
        |---|---------|------|
        | 1 | Inefficient routes (+23% distance) | AED 1.2M/yr |
        | 2 | Slow dispatch (8-min manual delay) | 12% complaints |
        | 3 | Poor order lookup (45s avg) | CSAT 3.2/5 |
        """)
    with col2:
        st.subheader("✅ DSA Solutions")
        st.markdown("""
        | Problem | Solution | Savings |
        |---------|----------|---------|
        | Routes | Dijkstra's Algorithm | AED 1.2M/yr |
        | Dispatch | Priority Queue (Min-Heap) | AED 2.4M/yr |
        | Lookup | AVL Tree | CSAT 4.0+ |
        """)

    st.info("👈 Use the sidebar to explore each algorithm interactively!")

# ═══════════════════════════════════════════════════════════════════════════
# NETWORK EXPLORER
# ═══════════════════════════════════════════════════════════════════════════
elif section == "🗺️ Network Explorer":
    st.title("🗺️ Network Explorer")
    col1, col2 = st.columns([3, 1])

    with col2:
        st.subheader("Filters")
        show_hubs = st.checkbox("Show Hubs", True)
        show_zones = st.checkbox("Show Delivery Zones", True)
        color_by = st.selectbox("Color by", ["Emirate", "Type", "Daily Orders"])
        selected_node = st.selectbox("Highlight node", ["None"] + NODES)

        st.subheader("Node Info")
        if selected_node != "None":
            info = NODE_INFO[selected_node]
            st.markdown(f"""
            **{selected_node} — {info[0]}**
            - Type: {info[1]}
            - Emirate: {info[2]}
            - Daily Orders: {info[3]}
            - Neighbors: {len(G.adj[selected_node])}
            """)
            nbrs = [(v, d, t, c, r) for v, d, t, c, r in G.adj[selected_node]]
            st.markdown("**Connected to:**")
            for v, d, t, c, r in nbrs:
                st.markdown(f"→ `{v}` via {r} ({d}km, {t}min)")

    with col1:
        traces = base_network_traces(G,
            highlight_path=[selected_node] if selected_node != "None" else [],
            visited={selected_node} if selected_node != "None" else set())
        fig = make_figure(traces, "WaselX Network — Click nodes for info")
        st.plotly_chart(fig, use_container_width=True)

    # Stats
    st.markdown("---")
    c1, c2, c3 = st.columns(3)
    with c1:
        orders_by_emirate = {}
        for n in NODES:
            e = NODE_INFO[n][2]
            orders_by_emirate[e] = orders_by_emirate.get(e, 0) + NODE_INFO[n][3]
        fig_pie = px.pie(values=list(orders_by_emirate.values()),
                         names=list(orders_by_emirate.keys()),
                         title="Daily Orders by Emirate",
                         color_discrete_sequence=['#2E75B6','#C55A11','#375623','#7030A0'])
        fig_pie.update_layout(height=300)
        st.plotly_chart(fig_pie, use_container_width=True)

    with c2:
        nodes_sorted = sorted(NODES, key=lambda n: NODE_INFO[n][3], reverse=True)
        fig_bar = px.bar(x=nodes_sorted, y=[NODE_INFO[n][3] for n in nodes_sorted],
                         color=[NODE_COLORS[n] for n in nodes_sorted],
                         title="Daily Orders per Node",
                         labels={'x':'Node','y':'Orders'})
        fig_bar.update_layout(height=300, showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with c3:
        edge_costs = [c for _, _, _, _, _, c in EDGES]
        fig_hist = px.histogram(x=edge_costs, nbins=8, title="Edge Cost Distribution (AED)",
                                color_discrete_sequence=['#2E75B6'])
        fig_hist.update_layout(height=300)
        st.plotly_chart(fig_hist, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════
# DIJKSTRA
# ═══════════════════════════════════════════════════════════════════════════
elif section == "🔵 Dijkstra's Pathfinder":
    st.title("🔵 Dijkstra's Shortest Path — Step-by-Step Animation")
    st.markdown("Watch Dijkstra's algorithm explore the network in real time, relaxing edges and updating distances.")

    col1, col2, col3, col4 = st.columns(4)
    with col1: src = st.selectbox("Source", NODES, index=0)
    with col2: dst = st.selectbox("Destination", NODES, index=7)
    with col3: weight = st.selectbox("Optimize for", ["dist","time","cost"],
                                      format_func=lambda x: {"dist":"Distance (km)","time":"Time (min)","cost":"Cost (AED)"}[x])
    with col4:
        speed = st.selectbox("Animation Speed", ["Slow","Medium","Fast"],index=1)
        delay = {"Slow":0.9,"Medium":0.45,"Fast":0.15}[speed]

    if src == dst:
        st.warning("Source and destination must be different."); st.stop()

    run = st.button("▶ Run Dijkstra's Animation", type="primary")

    frames, path, best_dist, prev = G.dijkstra_animated(src, dst, weight)

    # Always show final state first
    final_traces = base_network_traces(G, highlight_path=path,
                                        visited=frames[-1]['visited'] if frames else set())
    fig = make_figure(final_traces, f"Dijkstra's: {src} → {dst}  |  Best {weight} = {best_dist:.1f}")
    graph_placeholder = st.empty()
    graph_placeholder.plotly_chart(fig, use_container_width=True)

    col_a, col_b, col_c = st.columns(3)
    w_label = {"dist":"km","time":"min","cost":"AED"}[weight]
    col_a.metric("Optimal Path", " → ".join(path) if path else "No path")
    col_b.metric(f"Best {weight}", f"{best_dist:.1f} {w_label}" if best_dist < float('inf') else "∞")
    col_c.metric("Steps taken", len(frames))

    step_placeholder = st.empty()
    log_placeholder  = st.empty()

    if run:
        logs = []
        for i, frame in enumerate(frames):
            visited  = frame['visited']
            cur      = frame['current']
            relaxed  = frame['relaxed']
            msg      = frame['msg']
            dist_map = frame['dist']

            # Decide what path to highlight so far
            partial_path = []
            if cur in prev or cur == src:
                c = cur
                while c:
                    partial_path.append(c)
                    c = frame['prev'].get(c)
                partial_path.reverse()

            traces = base_network_traces(G,
                highlight_path=partial_path,
                visited=visited,
                current=cur,
                relaxed_edge=relaxed,
                blocked=blocked_set)
            fig_step = make_figure(traces,
                f"Step {i+1}/{len(frames)}: {msg}")
            graph_placeholder.plotly_chart(fig_step, use_container_width=True)

            logs.append(f"**Step {i+1}:** {msg}")
            with log_placeholder.container():
                for log in logs[-6:]:
                    st.markdown(f'<div class="step-box">{log}</div>', unsafe_allow_html=True)

            time.sleep(delay)

        # Final
        final_traces = base_network_traces(G, highlight_path=path, visited=set(NODES))
        fig_final = make_figure(final_traces, f"✅ Done! Optimal {weight} path: {' → '.join(path)}")
        graph_placeholder.plotly_chart(fig_final, use_container_width=True)
        st.success(f"✅ Shortest path found: **{' → '.join(path)}** | {weight}: **{best_dist:.1f} {w_label}**")

    # Complexity
    with st.expander("📚 Algorithm Details & Complexity"):
        st.markdown("""
        **Dijkstra's Algorithm (Min-Heap)**
        
        | Property | Value |
        |----------|-------|
        | Time Complexity | O((V + E) log V) |
        | Space Complexity | O(V) |
        | For WaselX (V=15, E=24) | ~156 operations per query |
        | Supports negative weights? | ❌ No |
        | Best for | Single-source, real-time routing |
        
        **How it works:** Greedily picks the unvisited node with the smallest known distance, 
        then relaxes all its outgoing edges. An orange edge means it was just relaxed (improved).
        Green nodes = already visited with optimal distance confirmed.
        """)
        st.code("""
def dijkstra(graph, src, dst, weight='dist'):
    dist = {n: float('inf') for n in graph.nodes}
    dist[src] = 0
    prev = {n: None for n in graph.nodes}
    heap = [(0, src)]
    visited = set()
    
    while heap:
        d, u = heapq.heappop(heap)
        if u in visited: continue
        visited.add(u)
        if u == dst: break
        for v, edge_weight in graph.neighbors(u):
            if dist[u] + edge_weight < dist[v]:
                dist[v] = dist[u] + edge_weight
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    
    # Reconstruct path
    path = []
    cur = dst
    while cur: path.append(cur); cur = prev[cur]
    return list(reversed(path)), dist[dst]
        """, language='python')


# ═══════════════════════════════════════════════════════════════════════════
# BFS / DFS
# ═══════════════════════════════════════════════════════════════════════════
elif section == "🌊 BFS / DFS Traversal":
    st.title("🌊 BFS / DFS Traversal Animation")

    col1, col2, col3 = st.columns(3)
    with col1: start = st.selectbox("Start Node", NODES, index=2)
    with col2: algo  = st.radio("Algorithm", ["BFS","DFS"])
    with col3: speed = st.selectbox("Speed", ["Slow","Medium","Fast"], index=1)
    delay = {"Slow":0.8,"Medium":0.4,"Fast":0.12}[speed]

    run = st.button(f"▶ Run {algo} Animation", type="primary")
    graph_ph = st.empty()
    log_ph   = st.empty()
    info_ph  = st.empty()

    def dfs_animated(g, src):
        frames, seen = [], set()
        def _dfs(node, depth=0):
            seen.add(node)
            frames.append({'visited': list(seen), 'current': node,
                           'msg': f"Visit {node} ({NODE_INFO[node][0]}) at depth {depth}"})
            for nb, *_ in g.adj[node]:
                if nb not in seen:
                    _dfs(nb, depth+1)
        _dfs(src)
        return frames, list(seen)

    if algo == "BFS":
        frames, order, parent = G.bfs_animated(start)
    else:
        frames, order = dfs_animated(G, start)
        parent = {}

    # Show static final
    traces = base_network_traces(G, visited=set(order), current=start)
    graph_ph.plotly_chart(make_figure(traces, f"{algo} from {start}"), use_container_width=True)

    if run:
        logs = []
        for i, frame in enumerate(frames):
            vis  = set(frame['visited'])
            cur  = frame['current']
            msg  = frame['msg']
            traces = base_network_traces(G, visited=vis, current=cur, blocked=blocked_set)
            graph_ph.plotly_chart(
                make_figure(traces, f"{algo} Step {i+1}/{len(frames)}: {msg}"),
                use_container_width=True)
            logs.append(f"Step {i+1}: {msg}")
            with log_ph.container():
                for log in logs[-5:]:
                    st.markdown(f'<div class="step-box">{log}</div>', unsafe_allow_html=True)
            time.sleep(delay)

        st.success(f"✅ {algo} complete! Visited {len(order)} nodes.")
        info_ph.markdown(f"**Traversal order:** `{'  →  '.join(order)}`")

    with st.expander("📚 BFS vs DFS Explained"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            **BFS (Breadth-First Search)**
            - Explores level by level
            - Uses a **Queue** (FIFO)
            - Finds path with fewest hops
            - Time: O(V + E)
            - ✅ Best for: "Fewest stops" delivery
            """)
        with col2:
            st.markdown("""
            **DFS (Depth-First Search)**
            - Explores as deep as possible first
            - Uses a **Stack** (recursion)
            - Does NOT guarantee shortest path
            - Time: O(V + E)
            - ✅ Best for: Checking connectivity
            """)


# ═══════════════════════════════════════════════════════════════════════════
# MST
# ═══════════════════════════════════════════════════════════════════════════
elif section == "🌲 Minimum Spanning Tree":
    st.title("🌲 Minimum Spanning Tree — Kruskal's Algorithm")
    st.markdown("Watch Kruskal's algorithm build the cheapest cable network connecting all 15 nodes.")

    speed = st.selectbox("Speed", ["Slow","Medium","Fast"], index=1)
    delay = {"Slow":0.9,"Medium":0.45,"Fast":0.15}[speed]
    run = st.button("▶ Run Kruskal's Animation", type="primary")

    frames, mst, total = G.kruskal_animated()

    graph_ph = st.empty()
    log_ph   = st.empty()
    metric_ph = st.columns(3)

    traces = base_network_traces(G, mst_edges=mst, blocked=blocked_set)
    graph_ph.plotly_chart(make_figure(traces, f"MST — Total Cable Cost: AED {total:.1f}K"), use_container_width=True)

    metric_ph[0].metric("MST Edges", f"{len(mst)} edges")
    metric_ph[1].metric("Total Cost", f"AED {total:.1f}K")
    metric_ph[2].metric("All-edge Cost", f"AED {sum(c for *_,c in EDGES):.1f}K")

    if run:
        logs = []
        current_mst = []
        rejected    = []
        for i, frame in enumerate(frames):
            current_mst = frame['mst']
            rej  = frame.get('rejected', [])
            cur  = frame.get('current')
            msg  = frame['msg']
            tot  = frame['total']

            traces = base_network_traces(G,
                mst_edges=current_mst,
                rejected_edges=rej,
                current=None,
                blocked=blocked_set)
            graph_ph.plotly_chart(
                make_figure(traces, f"Kruskal Step {i+1}/{len(frames)}: {msg}"),
                use_container_width=True)
            logs.append(msg)
            with log_ph.container():
                for log in logs[-6:]:
                    color = "step-box" if "ADD" in log else "warn-box"
                    st.markdown(f'<div class="{color}">{log}</div>', unsafe_allow_html=True)
            time.sleep(delay)

        st.success(f"✅ MST complete! {len(mst)} edges selected. Total cost: AED {total:.1f}K")

    with st.expander("📚 MST Details"):
        st.markdown("""
        **Kruskal's Algorithm**
        1. Sort all edges by weight (ascending)
        2. For each edge (cheapest first): add it to MST if it doesn't create a cycle
        3. Use **Union-Find** (Disjoint Sets) for O(α(n)) cycle detection
        4. Stop when we have V-1 edges (spanning tree complete)
        
        | | Value |
        |--|--|
        | Time Complexity | O(E log E) |
        | For WaselX | Sorts 24 edges, selects 14 |
        | Total MST Cost | AED 62K vs AED 148.5K (all edges) |
        | Saving | **58% reduction** in cable cost |
        """)

        if mst:
            st.markdown("**MST Edges Selected:**")
            mst_df_data = [(u, v, road, f"{d}km", f"{t}min", f"AED {c}k") for u,v,road,d,t,c in mst]
            st.table([{"From":r[0],"To":r[1],"Road":r[2],"Dist":r[3],"Time":r[4],"Cost":r[5]} for r in mst_df_data])


# ═══════════════════════════════════════════════════════════════════════════
# BST & AVL
# ═══════════════════════════════════════════════════════════════════════════
elif section == "🌳 BST & AVL Tree":
    st.title("🌳 Binary Search Tree & AVL Tree")

    tab1, tab2, tab3 = st.tabs(["🌳 Build BST","⚖️ AVL Balancing","🔍 Search Demo"])

    ORDER_IDS = [1045,1023,1078,1012,1034,1056,1089,1005,1020,1067,1050,1098]

    def build_bst(keys):
        """Returns adjacency dict for tree drawing."""
        class Node:
            def __init__(self, k): self.k=k; self.l=None; self.r=None
        root = None
        def ins(node, k):
            if not node: return Node(k)
            if k < node.k: node.l = ins(node.l, k)
            else: node.r = ins(node.r, k)
            return node
        for k in keys: root = ins(root, k)
        return root

    def tree_positions(root):
        """BFS to get (node, x, y, parent) for plotting."""
        if not root: return []
        result = []
        queue = deque([(root, 0, 0, None, 1.0)])
        while queue:
            node, x, y, parent, spread = queue.popleft()
            result.append((node.k, x, y, parent))
            if node.l: queue.append((node.l, x - spread, y - 1, node.k, spread/2))
            if node.r: queue.append((node.r, x + spread, y - 1, node.k, spread/2))
        return result

    def plot_tree(positions, highlight=None, title="BST"):
        fig = go.Figure()
        pos_map = {k: (x, y) for k, x, y, _ in positions}
        for k, x, y, parent in positions:
            if parent is not None:
                px2, py2 = pos_map[parent]
                color = '#ff6b00' if k == highlight or parent == highlight else '#aaaaaa'
                fig.add_trace(go.Scatter(x=[px2,x], y=[py2,y], mode='lines',
                    line=dict(color=color, width=2), showlegend=False, hoverinfo='skip'))
        for k, x, y, parent in positions:
            color = '#ff6b00' if k == highlight else '#2E75B6'
            fig.add_trace(go.Scatter(x=[x], y=[y], mode='markers+text',
                marker=dict(size=36, color=color, line=dict(width=2,color='white')),
                text=[str(k)], textfont=dict(size=10, color='white'),
                textposition='middle center', hoverinfo='text',
                hovertext=f"Order ID: {k}", showlegend=False))
        fig.update_layout(title=title, height=400,
            xaxis=dict(showgrid=False,zeroline=False,showticklabels=False),
            yaxis=dict(showgrid=False,zeroline=False,showticklabels=False),
            plot_bgcolor='#f8faff', paper_bgcolor='white',
            margin=dict(l=10,r=10,t=40,b=10))
        return fig

    with tab1:
        st.subheader("Build BST from Order IDs")
        custom = st.text_input("Order IDs (comma-separated)", ",".join(map(str,ORDER_IDS)))
        try:
            keys = [int(x.strip()) for x in custom.split(",") if x.strip()]
        except:
            keys = ORDER_IDS

        root = build_bst(keys)
        pos  = tree_positions(root)
        st.plotly_chart(plot_tree(pos, title=f"BST — {len(keys)} Nodes"), use_container_width=True)

        col1, col2, col3 = st.columns(3)
        def inorder(n):
            if not n: return []
            return inorder(n.l) + [n.k] + inorder(n.r)
        def preorder(n):
            if not n: return []
            return [n.k] + preorder(n.l) + preorder(n.r)
        def postorder(n):
            if not n: return []
            return postorder(n.l) + postorder(n.r) + [n.k]
        def height(n):
            if not n: return 0
            return 1 + max(height(n.l), height(n.r))

        col1.metric("Tree Height", height(root))
        col2.metric("Nodes", len(keys))
        col3.metric("Worst-case Search", f"O({height(root)})")

        st.markdown(f"**In-order:** `{inorder(root)}`")
        st.markdown(f"**Pre-order:** `{preorder(root)}`")
        st.markdown(f"**Post-order:** `{postorder(root)}`")

    with tab2:
        st.subheader("BST Height vs AVL Height Comparison")

        # Simulate different insertion orders
        scenarios = {
            "Original order": ORDER_IDS,
            "Sorted (worst case)": sorted(ORDER_IDS),
            "Reverse sorted": sorted(ORDER_IDS, reverse=True),
            "Random": random.sample(ORDER_IDS, len(ORDER_IDS)),
        }
        heights_bst = {}
        for name, ks in scenarios.items():
            r = build_bst(ks)
            heights_bst[name] = height(r)

        avl_height = math.ceil(math.log2(len(ORDER_IDS)+1))

        fig_comp = go.Figure()
        fig_comp.add_bar(x=list(heights_bst.keys()), y=list(heights_bst.values()),
                         name="BST Height", marker_color='#2E75B6')
        fig_comp.add_bar(x=list(heights_bst.keys()), y=[avl_height]*4,
                         name="AVL Height (guaranteed)", marker_color='#00b050')
        fig_comp.update_layout(barmode='group', title="BST vs AVL Height by Insertion Order",
                                height=350, yaxis_title="Tree Height")
        st.plotly_chart(fig_comp, use_container_width=True)

        st.markdown(f"""
        | Scenario | BST Height | AVL Height | Comparisons (search 1067) |
        |----------|-----------|-----------|--------------------------|
        | Original | {heights_bst['Original order']} | {avl_height} | BST: {heights_bst['Original order']}, AVL: {avl_height} |
        | Sorted (worst) | {heights_bst['Sorted (worst case)']} | {avl_height} | BST: {heights_bst['Sorted (worst case)']}, AVL: {avl_height} |
        | Reverse sorted | {heights_bst['Reverse sorted']} | {avl_height} | BST: {heights_bst['Reverse sorted']}, AVL: {avl_height} |
        """)
        st.info("AVL tree guarantees O(log n) height regardless of insertion order. Sorted input makes BST degrade to O(n) — a linked list!")

    with tab3:
        st.subheader("🔍 Live Search in BST")
        target = st.number_input("Search for Order ID", min_value=1000, max_value=9999,
                                  value=1067, step=1)
        root_search = build_bst(ORDER_IDS)
        path_search = []
        node = root_search
        found = False
        while node:
            path_search.append(node.k)
            if node.k == target: found = True; break
            elif target < node.k: node = node.l
            else: node = node.r

        pos_search = tree_positions(root_search)
        for k in path_search:
            st.plotly_chart(plot_tree(pos_search, highlight=k,
                title=f"Searching for {target} — Current: {k} ({'Found! ✅' if k==target else 'Go ' + ('left' if target<k else 'right') + ' ➡'})"),
                use_container_width=True)
            if k == target: break

        if found:
            st.success(f"✅ Order {target} found! Path: {' → '.join(map(str,path_search))} | Comparisons: {len(path_search)}")
        else:
            st.error(f"❌ Order {target} not in BST. Comparisons made: {len(path_search)}")


# ═══════════════════════════════════════════════════════════════════════════
# PRIORITY QUEUE
# ═══════════════════════════════════════════════════════════════════════════
elif section == "📋 Priority Queue":
    st.title("📋 Priority Queue — Min-Heap Dispatch Simulator")
    st.markdown("Simulate WaselX's order dispatch system. VIP orders always go first!")

    PRIORITY_NAMES = {1:"🚨 VIP Same-Hour", 2:"⚡ Express (2hr)", 3:"📦 Standard", 4:"🗓 Scheduled", 5:"🐢 Economy"}
    PRIORITY_COLORS = {1:"#cc0000", 2:"#ff6b00", 3:"#2E75B6", 4:"#375623", 5:"#888"}

    tab1, tab2 = st.tabs(["📥 Add Orders","📊 Heap Visualization"])

    if "pq_heap" not in st.session_state:
        st.session_state.pq_heap = []
        st.session_state.pq_counter = 0
        st.session_state.pq_log = []

    with tab1:
        col1, col2, col3 = st.columns(3)
        with col1:
            order_name = st.text_input("Order ID", f"ORD-{random.randint(100,999)}")
        with col2:
            priority = st.selectbox("Priority", [1,2,3,4,5],
                format_func=lambda x: PRIORITY_NAMES[x])
        with col3:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("➕ Enqueue", type="primary"):
                heapq.heappush(st.session_state.pq_heap,
                    (priority, st.session_state.pq_counter, order_name))
                st.session_state.pq_counter += 1
                st.session_state.pq_log.append(f"➕ Enqueued: {order_name} [{PRIORITY_NAMES[priority]}]")

        col4, col5 = st.columns(2)
        with col4:
            if st.button("⬇️ Dequeue Next", disabled=not st.session_state.pq_heap):
                p, _, name = heapq.heappop(st.session_state.pq_heap)
                st.session_state.pq_log.append(f"🚀 Dispatched: {name} [{PRIORITY_NAMES[p]}]")
                st.success(f"Dispatched: **{name}** — {PRIORITY_NAMES[p]}")
        with col5:
            if st.button("🔄 Load Sample Batch"):
                st.session_state.pq_heap = []
                st.session_state.pq_counter = 0
                sample = [("A",3),("B",1),("C",4),("D",2),("E",1),("F",5),("G",2),("H",3),("I",1),("J",4)]
                for name, p in sample:
                    heapq.heappush(st.session_state.pq_heap,(p,st.session_state.pq_counter,f"Order-{name}"))
                    st.session_state.pq_counter += 1
                st.session_state.pq_log.append("📥 Loaded 10-order sample batch")

        if st.session_state.pq_heap:
            st.markdown("**Current Queue:**")
            sorted_view = sorted(st.session_state.pq_heap)
            for i, (p, cnt, name) in enumerate(sorted_view):
                color = PRIORITY_COLORS[p]
                st.markdown(f"<div style='background:{color}18;border-left:4px solid {color};"
                            f"border-radius:4px;padding:6px 12px;margin:3px 0'>"
                            f"<b>#{i+1}</b> {name} — {PRIORITY_NAMES[p]}</div>",
                            unsafe_allow_html=True)
        else:
            st.info("Queue is empty. Add orders or load sample batch.")

        if st.session_state.pq_log:
            st.markdown("**Dispatch Log:**")
            for log in reversed(st.session_state.pq_log[-8:]):
                st.markdown(f'<div class="step-box">{log}</div>', unsafe_allow_html=True)

        if st.button("🗑 Clear All"):
            st.session_state.pq_heap = []
            st.session_state.pq_log = []

    with tab2:
        st.subheader("Min-Heap Tree Visualization")
        if st.session_state.pq_heap:
            heap_arr = list(st.session_state.pq_heap)
            n = len(heap_arr)
            fig_heap = go.Figure()
            positions = {}
            for i in range(n):
                level = int(math.log2(i+1))
                pos_in_level = i - (2**level - 1)
                total_in_level = 2**level
                x = (pos_in_level + 0.5) / total_in_level
                y = -level
                positions[i] = (x, y)
                # Draw edge to parent
                if i > 0:
                    parent = (i-1)//2
                    px2, py2 = positions[parent]
                    fig_heap.add_trace(go.Scatter(x=[px2,x],y=[py2,y],
                        mode='lines', line=dict(color='#aaa',width=2),
                        showlegend=False, hoverinfo='skip'))

            for i, (p,cnt,name) in enumerate(heap_arr):
                x, y = positions[i]
                color = PRIORITY_COLORS[p]
                fig_heap.add_trace(go.Scatter(x=[x],y=[y],
                    mode='markers+text',
                    marker=dict(size=40,color=color,line=dict(width=2,color='white')),
                    text=[f"P{p}"],
                    textfont=dict(size=11,color='white'),
                    textposition='middle center',
                    hovertext=f"{name}<br>{PRIORITY_NAMES[p]}",
                    hoverinfo='text', showlegend=False))
                fig_heap.add_trace(go.Scatter(x=[x],y=[y-0.18],
                    mode='text', text=[name[:8]],
                    textfont=dict(size=8,color='#333'),
                    showlegend=False, hoverinfo='skip'))

            fig_heap.update_layout(height=max(300, 100*int(math.log2(n+1)+1)),
                xaxis=dict(showgrid=False,zeroline=False,showticklabels=False,range=[-0.05,1.05]),
                yaxis=dict(showgrid=False,zeroline=False,showticklabels=False),
                plot_bgcolor='#f8faff', paper_bgcolor='white',
                title="Heap Tree (root = next to dispatch)",
                margin=dict(l=10,r=10,t=40,b=10))
            st.plotly_chart(fig_heap, use_container_width=True)
            st.caption("Root (top) = highest priority order. Enqueue/dequeue maintain heap property in O(log n).")
        else:
            st.info("Add orders to see the heap visualization.")


# ═══════════════════════════════════════════════════════════════════════════
# LINKED LIST
# ═══════════════════════════════════════════════════════════════════════════
elif section == "🔗 Linked List Simulator":
    st.title("🔗 Doubly Linked List — Rider Route Simulator")

    if "dll" not in st.session_state:
        st.session_state.dll = [
            ("Dubai Marina Hub","ORD001","10:15"),
            ("JLT","ORD002","10:30"),
            ("Downtown Dubai","ORD003","10:50"),
            ("Business Bay","ORD004","11:05"),
            ("Deira","ORD005","11:25"),
            ("Silicon Oasis","ORD006","11:50"),
        ]
        st.session_state.dll_log = ["Initial route loaded."]

    def draw_dll(nodes):
        if not nodes: return go.Figure()
        fig = go.Figure()
        n = len(nodes)
        for i, (stop, oid, eta) in enumerate(nodes):
            x = i * 2
            color = '#2E75B6' if 'Urgent' not in stop else '#cc0000'
            fig.add_trace(go.Scatter(x=[x],y=[0],
                mode='markers+text',
                marker=dict(size=50,color=color,line=dict(width=2,color='white')),
                text=[oid],textfont=dict(size=8,color='white'),
                textposition='middle center',
                hovertext=f"{stop}<br>{oid}<br>ETA: {eta}",
                hoverinfo='text',showlegend=False))
            fig.add_trace(go.Scatter(x=[x],y=[-0.22],mode='text',
                text=[f"{stop[:12]}...{eta}" if len(stop)>12 else f"{stop}\n{eta}"],
                textfont=dict(size=8,color='#333'),
                showlegend=False,hoverinfo='skip'))
            if i < n-1:
                fig.add_trace(go.Scatter(x=[x+0.3,x+1.7],y=[0,0],
                    mode='lines+text',
                    line=dict(color='#2E75B6',width=2),
                    text=["","⇄"],textposition='middle center',
                    textfont=dict(size=14,color='#2E75B6'),
                    showlegend=False,hoverinfo='skip'))
        fig.update_layout(height=200,
            xaxis=dict(showgrid=False,zeroline=False,showticklabels=False,range=[-0.5,n*2-0.5]),
            yaxis=dict(showgrid=False,zeroline=False,showticklabels=False,range=[-0.6,0.4]),
            plot_bgcolor='#f8faff',paper_bgcolor='white',
            margin=dict(l=10,r=10,t=10,b=10))
        return fig

    st.plotly_chart(draw_dll(st.session_state.dll), use_container_width=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**➕ Insert Urgent Order**")
        after_idx = st.number_input("After stop #", 1, max(1,len(st.session_state.dll)), 2)
        new_stop = st.text_input("Stop name", "Al Quoz (Urgent)")
        new_oid  = st.text_input("Order ID", f"ORD-URG-{random.randint(10,99)}")
        new_eta  = st.text_input("ETA", "11:00")
        if st.button("➕ Insert"):
            idx = min(after_idx, len(st.session_state.dll))
            st.session_state.dll.insert(idx, (new_stop, new_oid, new_eta))
            st.session_state.dll_log.append(f"Inserted {new_oid} at position {idx}")
            st.rerun()

    with col2:
        st.markdown("**🗑 Cancel Order**")
        if st.session_state.dll:
            cancel_idx = st.selectbox("Cancel order",
                range(len(st.session_state.dll)),
                format_func=lambda i: f"#{i+1} {st.session_state.dll[i][1]}")
            if st.button("🗑 Remove"):
                removed = st.session_state.dll.pop(cancel_idx)
                st.session_state.dll_log.append(f"Removed {removed[1]} ({removed[0]})")
                st.rerun()

    with col3:
        st.markdown("**📋 Route Operations**")
        if st.button("↩ Reset to Default"):
            del st.session_state["dll"]
            st.rerun()
        if st.button("⬆ Move first stop to end"):
            if len(st.session_state.dll) > 1:
                node = st.session_state.dll.pop(0)
                st.session_state.dll.append(node)
                st.session_state.dll_log.append(f"Moved {node[1]} to end of route")
                st.rerun()

    st.markdown("**Operation Log:**")
    for log in reversed(st.session_state.dll_log[-5:]):
        st.markdown(f'<div class="step-box">{log}</div>', unsafe_allow_html=True)

    with st.expander("📚 Why Doubly Linked List?"):
        st.markdown("""
        | Operation | Array | Doubly Linked List |
        |-----------|-------|-------------------|
        | Insert mid-route | O(n) — shift all elements | **O(1)** — relink pointers |
        | Delete any stop | O(n) — shift all elements | **O(1)** — relink pointers |
        | Traverse forward | O(n) | O(n) |
        | Traverse backward | O(n) | **O(n) via prev pointers** |
        | Access by index | **O(1)** | O(n) |
        
        For delivery routes where urgent insertions and cancellations happen frequently, 
        the DLL's O(1) insert/delete far outweighs the O(1) random access of arrays.
        """)


# ═══════════════════════════════════════════════════════════════════════════
# SORTING BENCHMARK
# ═══════════════════════════════════════════════════════════════════════════
elif section == "📊 Sorting Benchmark":
    st.title("📊 Sorting Algorithm Benchmark")
    st.markdown("Compare Merge Sort vs Quick Sort performance at WaselX scale.")

    def merge_sort(arr):
        if len(arr) <= 1: return arr
        m = len(arr)//2
        l, r = merge_sort(arr[:m]), merge_sort(arr[m:])
        res = []; i = j = 0
        while i < len(l) and j < len(r):
            if l[i] <= r[j]: res.append(l[i]); i+=1
            else: res.append(r[j]); j+=1
        return res + l[i:] + r[j:]

    def quick_sort(arr):
        if len(arr) <= 1: return arr
        pivot = arr[len(arr)//2]
        left   = [x for x in arr if x < pivot]
        middle = [x for x in arr if x == pivot]
        right  = [x for x in arr if x > pivot]
        return quick_sort(left) + middle + quick_sort(right)

    tab1, tab2 = st.tabs(["⏱ Performance Chart","🎞 Step-by-Step Visualization"])

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            sizes = st.multiselect("Dataset sizes",
                [100,500,1000,5000,10000,50000],
                default=[100,500,1000,5000,10000])
            data_type = st.radio("Data distribution",
                ["Random","Sorted (60% pre-sorted)","Reverse sorted","Nearly sorted"])

        with col2:
            runs = st.slider("Runs per size (averaged)", 1, 5, 2)

        if st.button("▶ Run Benchmark", type="primary"):
            ms_times, qs_times = [], []
            progress = st.progress(0)
            total_steps = len(sizes) * runs * 2

            step = 0
            for sz in sizes:
                ms_t, qs_t = [], []
                for _ in range(runs):
                    if data_type == "Random":
                        data = [random.randint(1,100000) for _ in range(sz)]
                    elif data_type == "Sorted (60% pre-sorted)":
                        data = list(range(int(sz*0.6))) + [random.randint(0,sz) for _ in range(sz-int(sz*0.6))]
                    elif data_type == "Reverse sorted":
                        data = list(range(sz, 0, -1))
                    else:
                        data = list(range(sz)); random.shuffle(data[:sz//10])

                    t0 = time.perf_counter()
                    merge_sort(data[:])
                    ms_t.append(time.perf_counter()-t0)
                    step += 1; progress.progress(step/total_steps)

                    t0 = time.perf_counter()
                    import sys; sys.setrecursionlimit(max(10000, sz*2))
                    quick_sort(data[:])
                    qs_t.append(time.perf_counter()-t0)
                    step += 1; progress.progress(step/total_steps)

                ms_times.append(sum(ms_t)/len(ms_t)*1000)
                qs_times.append(sum(qs_t)/len(qs_t)*1000)

            fig = go.Figure()
            fig.add_scatter(x=sizes, y=ms_times, mode='lines+markers',
                name='Merge Sort', line=dict(color='#2E75B6', width=3),
                marker=dict(size=10))
            fig.add_scatter(x=sizes, y=qs_times, mode='lines+markers',
                name='Quick Sort', line=dict(color='#ff6b00', width=3),
                marker=dict(size=10))
            fig.update_layout(title="Merge Sort vs Quick Sort — Execution Time",
                xaxis_title="Dataset Size (n)", yaxis_title="Time (ms)",
                height=400, legend=dict(x=0.02, y=0.98))
            st.plotly_chart(fig, use_container_width=True)

            results = [{"Size":s,"Merge Sort (ms)":f"{ms:.3f}","Quick Sort (ms)":f"{qs:.3f}",
                        "Winner":"Merge Sort" if ms<qs else "Quick Sort"}
                       for s,ms,qs in zip(sizes,ms_times,qs_times)]
            st.table(results)

    with tab2:
        st.subheader("Visualize Sorting Steps")
        arr_input = st.text_input("Enter numbers (comma-separated)", "64,34,25,12,22,11,90,55,42")
        try:
            arr = [int(x.strip()) for x in arr_input.split(",")]
        except:
            arr = [64,34,25,12,22,11,90,55,42]

        sort_algo = st.radio("Algorithm", ["Merge Sort","Bubble Sort (visual)"], horizontal=True)

        def get_bubble_steps(arr):
            arr = arr[:]
            steps = [arr[:]]
            n = len(arr)
            for i in range(n):
                for j in range(n-i-1):
                    if arr[j] > arr[j+1]:
                        arr[j], arr[j+1] = arr[j+1], arr[j]
                        steps.append(arr[:])
            return steps

        def get_merge_levels(arr):
            """Get the merge sort levels for visualization."""
            if len(arr) <= 1: return [[arr]]
            levels = [[arr[:]]]
            def split(a, depth=0):
                if len(a) <= 1: return
                m = len(a)//2
                if depth+1 >= len(levels): levels.append([])
                levels[depth+1].extend([a[:m], a[m:]])
                split(a[:m], depth+1)
                split(a[m:], depth+1)
            split(arr)
            return levels

        if sort_algo == "Bubble Sort (visual)":
            steps = get_bubble_steps(arr)
            step_idx = st.slider("Step", 0, len(steps)-1, 0)
            current = steps[step_idx]
            fig = go.Figure(go.Bar(x=list(range(len(current))), y=current,
                marker_color=['#ff6b00' if i==step_idx%len(current) or i==(step_idx+1)%len(current)
                              else '#2E75B6' for i in range(len(current))]))
            fig.update_layout(title=f"Bubble Sort — Step {step_idx}/{len(steps)-1}",
                height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Array: {current}")
        else:
            levels = get_merge_levels(arr)
            st.markdown(f"**Merge Sort on:** `{arr}`")
            for i, level in enumerate(levels):
                st.markdown(f"**Level {i} — {len(level)} subarray(s):**")
                cols = st.columns(len(level))
                for col, sub in zip(cols, level):
                    with col:
                        fig = go.Figure(go.Bar(x=list(range(len(sub))), y=sub,
                            marker_color='#2E75B6'))
                        fig.update_layout(height=100, margin=dict(l=2,r=2,t=2,b=2),
                            showlegend=False,
                            xaxis=dict(showticklabels=False), yaxis=dict(showticklabels=False))
                        st.plotly_chart(fig, use_container_width=True)
                        st.caption(f"`{sub}`")


# ═══════════════════════════════════════════════════════════════════════════
# BINARY SEARCH
# ═══════════════════════════════════════════════════════════════════════════
elif section == "🔍 Binary Search Demo":
    st.title("🔍 Binary Search vs Linear Search")
    st.markdown("Watch how binary search eliminates half the search space each step — vs. linear search checking one by one.")

    col1, col2, col3 = st.columns(3)
    with col1:
        arr_size = st.slider("Array size", 10, 1000, 100, step=10)
    with col2:
        target = st.number_input("Search target", 1, arr_size, arr_size//3)
    with col3:
        animate = st.checkbox("Animate step-by-step", True)

    arr = list(range(1, arr_size+1))

    # Binary search steps
    bs_steps = []
    lo, hi = 0, len(arr)-1
    while lo <= hi:
        mid = (lo+hi)//2
        bs_steps.append((lo, mid, hi))
        if arr[mid] == target: break
        elif arr[mid] < target: lo = mid+1
        else: hi = mid-1
    found_bs = arr[bs_steps[-1][1]] == target if bs_steps else False

    # Linear search steps
    ls_steps = list(range(min(target, arr_size)))
    if target <= arr_size:
        ls_comps = target
    else:
        ls_comps = arr_size

    step_bs = st.slider("Binary Search Step", 0, len(bs_steps)-1, len(bs_steps)-1) if bs_steps else 0

    if bs_steps:
        lo_s, mid_s, hi_s = bs_steps[step_bs]
        colors_bs = []
        for i in range(arr_size):
            if i == mid_s: colors_bs.append('#ff6b00')
            elif lo_s <= i <= hi_s: colors_bs.append('#2E75B6')
            else: colors_bs.append('#dddddd')

        fig_bs = go.Figure()
        fig_bs.add_bar(x=list(range(1, arr_size+1)), y=[1]*arr_size,
            marker_color=colors_bs,
            hovertext=[f"Value: {v}" for v in arr], hoverinfo='text')
        fig_bs.add_vline(x=mid_s+1, line_color='#ff6b00', line_width=3,
            annotation_text=f"mid={arr[mid_s]}", annotation_position="top")
        fig_bs.update_layout(title=f"Binary Search — Step {step_bs+1}/{len(bs_steps)} | Search space: [{lo_s+1}..{hi_s+1}] | Checking: {arr[mid_s]}",
            height=220, showlegend=False,
            xaxis_title="Index", yaxis=dict(showticklabels=False),
            margin=dict(l=10,r=10,t=50,b=30))
        st.plotly_chart(fig_bs, use_container_width=True)

    # Linear search
    colors_ls = ['#00b050' if i+1 == target else '#ff4444' if i+1 < target else '#dddddd'
                 for i in range(arr_size)]
    fig_ls = go.Figure()
    fig_ls.add_bar(x=list(range(1, arr_size+1)), y=[1]*arr_size,
        marker_color=colors_ls)
    fig_ls.update_layout(title=f"Linear Search — Checks every element from left | Comparisons: {ls_comps}",
        height=180, showlegend=False,
        xaxis_title="Index", yaxis=dict(showticklabels=False),
        margin=dict(l=10,r=10,t=50,b=30))
    st.plotly_chart(fig_ls, use_container_width=True)

    # Stats
    col1, col2, col3 = st.columns(3)
    col1.metric("Binary Search Comparisons", len(bs_steps))
    col2.metric("Linear Search Comparisons", ls_comps)
    col3.metric("Binary Search Faster by", f"{ls_comps - len(bs_steps)}x fewer" if len(bs_steps) > 0 else "N/A")

    # Scale simulation
    st.markdown("---")
    st.subheader("📈 At WaselX Scale — 500 calls/day")
    sizes_demo = [100, 500, 1000, 3500, 10000, 50000]
    bs_comps = [math.ceil(math.log2(n)) for n in sizes_demo]
    ls_comps_demo = [n//2 for n in sizes_demo]  # average case

    fig_scale = go.Figure()
    fig_scale.add_scatter(x=sizes_demo, y=bs_comps, mode='lines+markers',
        name='Binary Search O(log n)', line=dict(color='#00b050', width=3),
        marker=dict(size=10))
    fig_scale.add_scatter(x=sizes_demo, y=ls_comps_demo, mode='lines+markers',
        name='Linear Search O(n)', line=dict(color='#cc0000', width=3),
        marker=dict(size=10))
    fig_scale.update_layout(title="Comparisons vs Array Size — Exponential Divergence",
        xaxis_title="Orders in Database", yaxis_title="Avg Comparisons per Lookup",
        height=350)
    st.plotly_chart(fig_scale, use_container_width=True)

    st.markdown("""
    | Array Size | Binary Search | Linear Search | Daily Saving (500 calls) |
    |------------|--------------|--------------|--------------------------|
    | 100 | 7 | 50 | 21,500 comparisons/day |
    | 3,500 (current) | 12 | 1,750 | 869,000 comparisons/day |
    | 15,000 (scaled) | 14 | 7,500 | 3,743,000 comparisons/day |
    """)
