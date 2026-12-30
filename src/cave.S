// Cave 1 (tail of TrackedDevice::SetLPFTimeCompensation) + cave 2 (ErrStateEKFCR::GetPose)
    .text
    .globl cave1
cave1:                              // x0 = TrackedDevice*, x30 = caller
    stp  x29, x30, [sp, #-0x20]!
    str  x19, [sp, #0x10]
    mov  x29, sp
    mov  x19, x0
    bl   plt_GetInstance
    mov  w1, #2                     // re-read gunmode/hwlpf/onehandfusion only
    bl   plt_ReloadPara
    adrp x1, hwlpf
    add  x1, x1, :lo12:hwlpf
    mov  x0, x19
    ldr  w8, [x1]
    ldr  x19, [sp, #0x10]
    ldp  x29, x30, [sp], #0x20
    cbz  w8, 1f                     // 0 = stock behaviour
    cmp  w8, #2
    b.ls 2f                         // 1 = 60 Hz, 2 = 20 Hz
    adrp x1, zero                   // 3 = raw: force HW LPF off
    add  x1, x1, :lo12:zero
2:  b    plt_SetLPFLevel
1:  b    plt_SetLPFProp
    .globl cave2
cave2:                              // w8 = blend active flag, x9 = &flag
    cbz  w8, gp_done
    adrp x10, hwlpf
    ldr  w10, [x10, :lo12:hwlpf]
    cmp  w10, #3
    b.eq gp_clear
    b    gp_blend
