v {xschem version=3.4.8RC file_version=1.3}
G {}
K {type=subcircuit
format="@name @pinlist @symname"
template="name=x1"
}
V {}
S {}
F {}
E {}
N -570 -110 -570 -100 {lab=#net1}
N -60 -110 -60 -100 {lab=#net1}
N -330 -100 -330 -80 {lab=#net1}
N -230 -140 -60 -140 {lab=VSS}
N -570 -180 -440 -180 {lab=out_n}
N -210 -180 -60 -180 {lab=out_p}
N -330 -50 -310 -50 {lab=VSS}
N -310 -50 -310 0 {lab=VSS}
N -570 -140 -420 -140 {lab=VSS}
N -440 -630 -440 -580 {lab=VDD}
N -210 -630 -210 -580 {lab=VDD}
N -330 -0 -310 0 {lab=VSS}
N -310 0 -230 0 {lab=VSS}
N -610 0 -420 0 {lab=VSS}
N -570 -180 -570 -170 {lab=out_n}
N -330 -20 -330 -0 {lab=VSS}
N -60 -180 -60 -170 {lab=out_p}
N -620 -630 -440 -630 {lab=VDD}
N -330 -100 -60 -100 {lab=#net1}
N -570 -100 -330 -100 {lab=#net1}
N -440 -630 -210 -630 {lab=VDD}
N -420 0 -330 -0 {lab=VSS}
N -230 -140 -230 0 {lab=VSS}
N -420 -140 -420 0 {lab=VSS}
N -740 -140 -610 -140 {lab=in_p}
N -20 -140 100 -140 {lab=in_n}
N -480 -460 -440 -460 {lab=out_n}
N -210 -460 -170 -460 {lab=out_p}
N -370 -50 -370 40 {lab=tail_bias}
N -610 40 -370 40 {lab=tail_bias}
N -210 -460 -210 -180 {lab=out_p}
N -440 -460 -440 -180 {lab=out_n}
N -440 -520 -440 -460 {lab=out_n}
N -210 -520 -210 -460 {lab=out_p}
C {sg13cmos5l_pr/sg13_lv_nmos.sym} -590 -140 0 0 {name=M1
l="'clk_buf_fwd_l'"
w="'clk_buf_fwd_w * clk_buf_in_out_ratio'"
ng="'clk_buf_fwd_fingers'"
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=1}
C {sg13cmos5l_pr/sg13_lv_nmos.sym} -350 -50 0 0 {name=M3
l="'clk_buf_tail_l'"
w="'clk_buf_fwd_w * clk_buf_in_out_ratio * clk_buf_tail_ratio'"
ng="'clk_buf_tail_fingers'"
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=1}
C {ipin.sym} -610 0 0 0 {name=p1 sig_type=std_logic lab=VSS}
C {sg13cmos5l_pr/sg13_lv_nmos.sym} -40 -140 0 1 {name=M2
l="'clk_buf_fwd_l'"
w="'clk_buf_fwd_w * clk_buf_in_out_ratio'"
ng="'clk_buf_fwd_fingers'"
m=1
model=sg13_lv_nmos
spiceprefix=X
mm_ok=1}
C {sg13cmos5l_pr/rhigh.sym} -440 -550 0 1 {name=R1
w="'clk_buf_load_w'"
l="'clk_buf_load_l'"
model=rhigh
spiceprefix=X
m=1
body=VSS
b=0
mm_ok=1}
C {sg13cmos5l_pr/rhigh.sym} -210 -550 0 0 {name=R2
w="'clk_buf_load_w'"
l="'clk_buf_load_l'"
model=rhigh
spiceprefix=X
m=1
body=VSS
b=0
mm_ok=1}
C {ipin.sym} -610 -630 0 0 {name=p2 sig_type=std_logic lab=VDD}
C {opin.sym} -480 -460 0 1 {name=p5 sig_type=std_logic lab=out_n}
C {opin.sym} -170 -460 0 0 {name=p6 sig_type=std_logic lab=out_p}
C {ipin.sym} -740 -140 0 0 {name=p3 sig_type=std_logic lab=in_p}
C {ipin.sym} 100 -140 0 1 {name=p4 sig_type=std_logic lab=in_n}
C {ipin.sym} -610 40 0 0 {name=p7 sig_type=std_logic lab=tail_bias}
C {code_shown.sym} 75 -1085 0 0 {name="NGSPICE2" only_toplevel="true" format="tcleval( @value )" value="
.param clk_buf_fwd_l=0.13u
.param clk_buf_fwd_w=10u
.param clk_buf_fwd_fingers=8
.param clk_buf_in_out_ratio=0.45

.param clk_buf_tail_l=0.30u
.param clk_buf_tail_ratio=4
.param clk_buf_tail_fingers=4

.param clk_buf_load_w=2u
.param clk_buf_load_r=2.5k
.param clk_buf_load_l=3.48764706u

.param clk_buf_neg_ratio=0.04
.param clk_buf_neg_w=0.40u
.param clk_buf_neg_fingers=1
.param clk_buf_neg_tail_ratio=5
.param clk_buf_neg_tail_adjust=1.5

.param clk_buf_tail_current=200u

.param clk_buf_tb_freq=3.22265625G


" spice_ignore}
C {sg13g2_pr/annotate_fet_params.sym} -690 -420 0 0 {name=annot1 ref=M1}
