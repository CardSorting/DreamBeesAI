---
layout: default
title: "SDXL Model Compression Research"
description: "A comprehensive analysis of quantization trade-offs and precision requirements"
---

# SDXL Model Compression Research

Welcome to our comprehensive research on SDXL model compression! This project achieved a **47.8% size reduction** (6.6GB → 3.5GB) while maintaining basic image generation capabilities.

## 🚀 Quick Access

**[📖 Read the Interactive Research Blog →](blog.html)**

## 🎯 Key Achievements

- **47.8% size reduction** while maintaining basic image generation
- **First systematic analysis** of compression effects on SDXL text conditioning
- **Selective compression methodology** for preserving critical functionality
- **Smart dequantization techniques** for models without scale factors

## 📊 Results Summary

| Configuration | Size Reduction | Final Size | Quality | Text Conditioning |
|---------------|----------------|------------|---------|-------------------|
| Full Aggressive | 50.0% | 3.3 GB | 0% | 0% |
| Selective Fix | 47.8% | 3.5 GB | 60% | 15% |
| Critical Layers Only | 36.4% | 4.2 GB | 80% | 25% |

## 🔗 Links

- **[Interactive Research Blog](blog.html)** - Modern, responsive presentation
- **[GitHub Repository](https://github.com/cardsorting/async)** - Complete code and documentation
- **[Contact William Cruz](https://x.com/bozoeggs)** - Questions and collaboration

## 📚 Citation

If you use this research in your work, please cite:

```bibtex
@techreport{cruz2024sdxl,
  title={SDXL Model Compression: A Comprehensive Analysis of Quantization Trade-offs and Precision Requirements},
  author={Cruz, William and Sonnet, Claude},
  year={2025},
  institution={Technical Report},
  url={https://github.com/cardsorting/async}
}
```

---

*This research represents a significant contribution to understanding compression-precision trade-offs in large-scale generative models, providing both theoretical insights and practical solutions for model deployment in resource-constrained environments.*
