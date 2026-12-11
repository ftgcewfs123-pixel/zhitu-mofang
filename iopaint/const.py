import os
from typing import List

from iopaint.brand import load_brand

_BRAND_NAME = load_brand()["name"]

INSTRUCT_PIX2PIX_NAME = "timbrooks/instruct-pix2pix"
KANDINSKY22_NAME = "kandinsky-community/kandinsky-2-2-decoder-inpaint"
POWERPAINT_NAME = "Sanster/PowerPaint-V1-stable-diffusion-inpainting"
ANYTEXT_NAME = "Sanster/AnyText"

DIFFUSERS_SD_CLASS_NAME = "StableDiffusionPipeline"
DIFFUSERS_SD_INPAINT_CLASS_NAME = "StableDiffusionInpaintPipeline"
DIFFUSERS_SDXL_CLASS_NAME = "StableDiffusionXLPipeline"
DIFFUSERS_SDXL_INPAINT_CLASS_NAME = "StableDiffusionXLInpaintPipeline"

MPS_UNSUPPORT_MODELS = [
    "lama",
    "ldm",
    "zits",
    "mat",
    "fcf",
    "cv2",
    "manga",
]

DEFAULT_MODEL = "lama"
AVAILABLE_MODELS = ["lama", "ldm", "zits", "mat", "fcf", "manga", "cv2", "migan"]
DIFFUSION_MODELS = [
    "runwayml/stable-diffusion-inpainting",
    "Uminosachi/realisticVisionV51_v51VAE-inpainting",
    "redstonehero/dreamshaper-inpainting",
    "Sanster/anything-4.0-inpainting",
    "diffusers/stable-diffusion-xl-1.0-inpainting-0.1",
    "Fantasy-Studio/Paint-by-Example",
    "RunDiffusion/Juggernaut-XI-v11",
    "SG161222/RealVisXL_V5.0",
    "eienmojiki/Anything-XL",
    POWERPAINT_NAME,
    ANYTEXT_NAME,
]

NO_HALF_HELP = "使用全精度 fp32。如果扩散模型结果总是黑色或绿色，请开启此项。"

CPU_OFFLOAD_HELP = "把扩散模型权重卸载到内存，以降低显存占用。"

LOW_MEM_HELP = "开启注意力切片和 VAE 分块，降低显存占用。"

DISABLE_NSFW_HELP = "关闭扩散模型的 NSFW 检查。"

CPU_TEXTENCODER_HELP = "在 CPU 上运行文本编码器，以降低显存占用。"

SD_CONTROLNET_CHOICES: List[str] = [
    "lllyasviel/control_v11p_sd15_canny",
    # "lllyasviel/control_v11p_sd15_seg",
    "lllyasviel/control_v11p_sd15_openpose",
    "lllyasviel/control_v11p_sd15_inpaint",
    "lllyasviel/control_v11f1p_sd15_depth",
]

SD_BRUSHNET_CHOICES: List[str] = [
    "Sanster/brushnet_random_mask",
    "Sanster/brushnet_segmentation_mask",
]

SD2_CONTROLNET_CHOICES = [
    "thibaud/controlnet-sd21-canny-diffusers",
    "thibaud/controlnet-sd21-depth-diffusers",
    "thibaud/controlnet-sd21-openpose-diffusers",
]

SDXL_CONTROLNET_CHOICES = [
    "thibaud/controlnet-openpose-sdxl-1.0",
    "destitech/controlnet-inpaint-dreamer-sdxl",
    "diffusers/controlnet-canny-sdxl-1.0",
    "diffusers/controlnet-canny-sdxl-1.0-mid",
    "diffusers/controlnet-canny-sdxl-1.0-small",
    "diffusers/controlnet-depth-sdxl-1.0",
    "diffusers/controlnet-depth-sdxl-1.0-mid",
    "diffusers/controlnet-depth-sdxl-1.0-small",
]

SDXL_BRUSHNET_CHOICES = [
    "Regulus0725/random_mask_brushnet_ckpt_sdxl_regulus_v1"
]

LOCAL_FILES_ONLY_HELP = "加载扩散模型时只使用本地文件，不连接 Hugging Face。"

DEFAULT_MODEL_DIR = os.path.abspath(
    os.getenv("XDG_CACHE_HOME", os.path.join(os.path.expanduser("~"), ".cache"))
)

MODEL_DIR_HELP = f"模型下载目录（也可设置环境变量 XDG_CACHE_HOME）。默认下载到 {DEFAULT_MODEL_DIR}"

OUTPUT_DIR_HELP = "处理结果会自动保存到输出目录。"

MASK_DIR_HELP = "可以在文件管理中查看蒙版。"

INPUT_HELP = "输入是图片时会默认打开；输入是文件夹时可以在文件管理中浏览。"

GUI_HELP = f"以桌面应用方式启动{_BRAND_NAME}"

QUALITY_HELP = "图片编码质量，0-100。默认 95，质量越高文件越大。"

INTERACTIVE_SEG_HELP = "启用 Segment Anything 交互式分割。"
INTERACTIVE_SEG_MODEL_HELP = "模型大小：mobile_sam < vit_b < vit_l < vit_h。越大越准，也越慢。"
REMOVE_BG_HELP = "启用去除背景插件。BRIA RMBG 权重仅限非商业用途。"
REMOVE_BG_DEVICE_HELP = "去背插件设备。cuda 仅支持 briaai 模型（briaai/RMBG-1.4 与 briaai/RMBG-2.0）。"
ANIMESEG_HELP = "启用动漫分割插件。该插件始终在 CPU 上运行。"
REALESRGAN_HELP = "启用 RealESRGAN 超分辨率。"
GFPGAN_HELP = "启用人脸修复 GFPGAN。若要同时增强背景，请同时启用 RealESRGAN。"
RESTOREFORMER_HELP = "启用人脸修复 RestoreFormer。若要同时增强背景，请同时启用 RealESRGAN。"
GIF_HELP = "启用 GIF 插件，用来对比原图和修复结果。"

INBROWSER_HELP = f"启动后用默认浏览器打开{_BRAND_NAME}"
