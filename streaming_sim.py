import streamlit as st
import pandas as pd
import os
import io

# ==========================================
# CẤU HÌNH GIAO DIỆN
# ==========================================
st.set_page_config(layout="wide", page_title="ABR Streaming Simulation")
st.markdown("<h2 style='text-align: center; color: #ff4b4b;'>Mô phỏng Trải nghiệm Streaming: Fixed vs Optimized Ladder</h2>", unsafe_allow_html=True)
st.markdown("---")

# Thư mục chứa video của bạn
VIDEO_DIR = "/Users/angelinacu/Desktop/Study/Nén/ass_2/encoded_videos"

# ==========================================
# 1. TẢI DỮ LIỆU
# ==========================================
@st.cache_data
def load_data():
    # 1. DỮ LIỆU THANG TỐI ƯU CỦA BẠN (Optimized Convex Hull)
    opt_csv = """Target_Network_kbps,Resolution,Optimal_FPS,CRF,Est_Actual_Bitrate,Est_VMAF
50,360p,24,34,47.46,64.15
200,720p,24,26,177.62,93.8
400,720p,60,26,310.84,97.3
800,720p,60,20,512.68,99.01
1500,720p,60,14,932.96,99.68
3000,720p,60,14,932.96,99.68
4500,720p,60,14,932.96,99.68"""
    df_opt = pd.read_csv(io.StringIO(opt_csv))
    df_opt.set_index("Target_Network_kbps", inplace=True)

    # 2. DỮ LIỆU THANG TRUYỀN THỐNG (Baseline)
    # Mô phỏng cách các hệ thống cũ làm: Gắn cứng độ phân giải với CRF 30 (chất lượng trung bình)
    base_csv = """Target_Network_kbps,Resolution,FPS,CRF,Actual_Bitrate,VMAF
50,144p,30,30,26.66,19.02
200,240p,30,30,47.82,52.76
400,360p,30,30,76.94,72.06
800,720p,30,30,171.89,92.92
1500,720p,30,26,222.03,95.30
3000,720p,30,20,366.20,97.01
4500,720p,30,14,666.40,97.68"""
    df_base = pd.read_csv(io.StringIO(base_csv))
    df_base.set_index("Target_Network_kbps", inplace=True)
    
    return df_opt, df_base

df_opt, df_base = load_data()

# ==========================================
# 2. HÀM TÌM ĐƯỜNG DẪN VIDEO
# ==========================================
def get_video_path(res, crf):
    # Dựa vào cấu trúc file của bạn: output_144p_crf14.mp4
    filename = f"output_{res}_crf{crf}.mp4"
    return os.path.join(VIDEO_DIR, filename)

# ==========================================
# 3. GIAO DIỆN ĐIỀU KHIỂN & HIỂN THỊ
# ==========================================
st.markdown("### Băng thông mạng hiện tại của người dùng (Network Bandwidth)")
target_networks = [50, 200, 400, 800, 1500, 3000, 4500]
current_bw = st.select_slider(
    "Kéo thanh trượt để mô phỏng (Đơn vị: kbps):",
    options=target_networks,
    value=400
)

# Lấy dữ liệu cấu hình tại mức băng thông được chọn
opt = df_opt.loc[current_bw]
base = df_base.loc[current_bw]

st.markdown("---")
col1, col2 = st.columns(2)

# ==============================
# CỘT 1: HỆ THỐNG TRUYỀN THỐNG
# ==============================
with col1:
    st.markdown("<h3 style='text-align: center; color: #888;'>Truyền thống (Fixed Ladder)</h3>", unsafe_allow_html=True)
    
    # 1. Phát Video
    vid_path_base = get_video_path(base['Resolution'], base['CRF'])
    if os.path.exists(vid_path_base):
        st.video(vid_path_base)
    else:
        st.error(f" Thiếu file: {os.path.basename(vid_path_base)}")
        
    # 2. Thông số
    st.metric(label="Cấu hình nén (Resolution & CRF)", value=f"{base['Resolution']} - CRF {base['CRF']}")
    st.metric(label="Tốc độ khung hình (FPS)", value=f"{base['FPS']} fps")
    st.metric(label="Băng thông thực tế tiêu thụ", value=f"{base['Actual_Bitrate']:.2f} kbps")
    st.metric(label="Điểm VMAF (Chất lượng ảnh)", value=f"{base['VMAF']:.2f}")

# ==============================
# CỘT 2: HỆ THỐNG TỐI ƯU CỦA BẠN
# ==============================
with col2:
    st.markdown("<h3 style='text-align: center; color: #00a4eb;'>Tối ưu hóa (Convex Hull của bạn)</h3>", unsafe_allow_html=True)
    
    # 1. Phát Video (Bỏ qua FPS khi gọi tên file vì file gốc không chứa FPS)
    vid_path_opt = get_video_path(opt['Resolution'], opt['CRF'])
    if os.path.exists(vid_path_opt):
        st.video(vid_path_opt)
    else:
        st.error(f" Thiếu file: {os.path.basename(vid_path_opt)}")
        
    # 2. Tính Delta so sánh
    vmaf_diff = opt['Est_VMAF'] - base['VMAF']
    bitrate_diff = opt['Est_Actual_Bitrate'] - base['Actual_Bitrate']
    
    # 3. Thông số
    st.metric(label="Cấu hình nén (Resolution & CRF)", value=f"{opt['Resolution']} - CRF {opt['CRF']}")
    
    # Nếu FPS giảm để tiết kiệm, hiện cảnh báo nhỏ màu xám
    fps_delta = f"Hạ khung hình để tăng nét" if opt['Optimal_FPS'] < 30 else f"Tăng độ mượt" if opt['Optimal_FPS'] > 30 else ""
    st.metric(label="Tốc độ khung hình (FPS)", value=f"{opt['Optimal_FPS']} fps", delta=fps_delta, delta_color="off")
    
    st.metric(label="Băng thông thực tế tiêu thụ", value=f"{opt['Est_Actual_Bitrate']:.2f} kbps", 
              delta=f"{bitrate_diff:.2f} kbps (tiết kiệm hơn)", delta_color="inverse")
    
    st.metric(label="Điểm VMAF (Chất lượng ảnh)", value=f"{opt['Est_VMAF']:.2f}", 
              delta=f"{vmaf_diff:.2f} điểm (đẹp hơn)", delta_color="normal")
              
st.markdown("---")
