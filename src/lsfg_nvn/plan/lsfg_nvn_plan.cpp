// Dung san "ke hoach" LSFG (anh, UBO, danh sach dispatch tung phase) tren laptop cho nhanh NVN trong SaltyNX Core.
// Logic giong src/gl_backend.cpp cua lsfg_switch. Ra file nhi phan LNVP (little endian).
// lsfg_nvn_plan <Cache/Deko3D/Performance> <rong> <cao> <flow 2|4> <performance 0|1> <ra.bin>
#include <lsfg/backend/binding.hpp>
#include <lsfg/backend/cache_load.hpp>
#include <lsfg/backend/layout.hpp>
#include <lsfg/backend/schedule.hpp>
#include <lsfg/common/cache_format.hpp>
#include <lsfg/common/cache_store.hpp>
#include <lsfg/common/error.hpp>
#include <lsfg/common/image_graph.hpp>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>

namespace backend = ::lsfg::backend;
namespace graph = ::lsfg::graph;

static std::vector<uint8_t> out;
static void u32(uint32_t v) { for (int i = 0; i < 4; i++) out.push_back(uint8_t(v >> (8 * i))); }

int main(int argc, char **argv) {
  if (argc < 7) { std::fprintf(stderr, "dung: %s <dk_cache_dir> <w> <h> <flow> <perf> <out>\n", argv[0]); return 2; }
  const uint32_t W = std::atoi(argv[2]), H = std::atoi(argv[3]);
  graph::Config config{};
  config.performance = std::atoi(argv[5]) != 0;
  config.generated_frames = 1;
  config.flow_numerator = 1;
  config.flow_denominator = std::atoi(argv[4]) >= 3 ? 4u : 2u;
  ::lsfg::cache::Loaded cache;
  if (auto e = ::lsfg::cache::read(argv[1], cache); !::lsfg::succeeded(e)) { std::fprintf(stderr, "doc cache loi %s\n", std::string(::lsfg::error_name(e)).c_str()); return 1; }
  if (auto e = graph::build(config, cache.graph); !::lsfg::succeeded(e)) { std::fprintf(stderr, "build graph loi\n"); return 1; }
  backend::Schedule sched;
  if (auto e = backend::schedule(cache.graph, sched); !::lsfg::succeeded(e) || sched.cycle == 0) { std::fprintf(stderr, "schedule loi\n"); return 1; }
  backend::Plan plan;
  const backend::Request req{.config = config, .precision = ::lsfg::cache::Precision::high, .output = {W, H}, .memory_budget_bytes = 128ull << 20};
  backend::Rejection why;
  if (!backend::accept(cache, req, plan, why)) { std::fprintf(stderr, "accept loi: %s\n", std::string(why.reason).c_str()); return 1; }
  backend::DescriptorLayout layout;
  if (auto e = backend::describe(cache.graph, layout); !::lsfg::succeeded(e)) { std::fprintf(stderr, "layout loi\n"); return 1; }

  u32(0x50564E4C); u32(1); u32(W); u32(H);
  u32(uint32_t(plan.images.size())); u32(uint32_t(cache.passes.size())); u32(sched.cycle); u32(sched.warmup_frames);
  u32(plan.uniform_buffers); u32(backend::uniform_buffer_stride); u32(graph::history_image_count);
  uint64_t bytes = 0;
  for (const auto &im : plan.images) {
    u32(im.extent.width); u32(im.extent.height); u32(uint32_t(im.format)); u32(uint32_t(im.role));
    bytes += uint64_t(im.extent.width) * im.extent.height * graph::bytes_per_pixel(im.format);
  }
  for (const auto &pass : cache.passes) u32(pass.entry.resource_id);
  for (uint32_t i = 0; i < plan.uniform_buffers; ++i) {
    const graph::ConstantBuffer cb = graph::constant_buffer(i, config);
    uint8_t buf[backend::uniform_buffer_stride] = {};
    std::memcpy(buf, &cb, sizeof(cb));
    out.insert(out.end(), buf, buf + sizeof(buf));
  }
  uint32_t maxTex = 0, maxSto = 0;
  for (uint32_t phase = 0; phase < sched.cycle; ++phase) {
    u32(uint32_t(cache.graph.dispatches.size()));
    for (uint32_t d = 0; d < cache.graph.dispatches.size(); ++d) {
      backend::DispatchBinding b;
      if (auto e = backend::bind(cache, plan, layout, d, phase, b); !::lsfg::succeeded(e)) { std::fprintf(stderr, "bind loi d=%u\n", d); return 1; }
      u32(b.pass); u32(b.groups_x); u32(b.groups_y); u32(b.texture_count); u32(b.storage_count);
      u32(b.uniform_slot); u32(b.uniform_buffer);
      for (uint32_t i = 0; i < b.texture_count; ++i) { u32(b.textures[i].slot); u32(b.textures[i].image); u32(b.textures[i].sampler); }
      for (uint32_t i = 0; i < b.storage_count; ++i) { u32(b.storages[i].slot); u32(b.storages[i].image); }
      if (b.texture_count > maxTex) maxTex = b.texture_count;
      if (b.storage_count > maxSto) maxSto = b.storage_count;
    }
  }
  // bang sampler (giong gl_backend): edge = clamp-to-edge, con lai clamp-to-border; white = mau vien trang
  u32(backend::sampler_descriptor_count);
  for (uint32_t i = 0; i < backend::sampler_descriptor_count; ++i) {
    const bool edge = i == uint32_t(graph::Sampler::edge) || i == backend::introduced_sampler;
    u32(edge ? 1u : 0u); u32(i == uint32_t(graph::Sampler::border_white) ? 1u : 0u);
  }
  FILE *f = std::fopen(argv[6], "wb");
  std::fwrite(out.data(), 1, out.size(), f); std::fclose(f);
  std::printf("ok %ux%u flow %ux%u: %zu anh (%.1f MB), %zu pass, cycle %u warmup %u, ubo %u, %u dispatch/phase, max tex %u sto %u, %zu B\n",
              W, H, plan.flow.width, plan.flow.height, plan.images.size(), bytes / 1048576.0, cache.passes.size(), sched.cycle,
              sched.warmup_frames, plan.uniform_buffers, uint32_t(cache.graph.dispatches.size()), maxTex, maxSto, out.size());
  for (size_t i = 0; i < plan.images.size(); ++i)
    std::printf("  anh %zu: %ux%u fmt %u role %u\n", i, plan.images[i].extent.width, plan.images[i].extent.height,
                unsigned(plan.images[i].format), unsigned(plan.images[i].role));
  for (size_t i = 0; i < cache.passes.size(); ++i) std::printf("  pass %zu -> r%u\n", i, cache.passes[i].entry.resource_id);
  return 0;
}
