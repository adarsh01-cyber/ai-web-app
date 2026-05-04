"""
AURA — Persona Engine (Core Differentiator)
Blueprint-style face rendering from uploaded images.
Generates stylized persona data for the frontend Canvas/WebGL renderer.
"""

import base64
import io
import uuid
from typing import Optional, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps, ImageDraw

from backend.models.schemas import PersonaState


class PersonaEngine:
    """Generates blueprint-style persona visuals from uploaded images."""

    def generate_blueprint_face(self, image_data: bytes) -> Dict:
        """
        Convert an uploaded image to a blueprint-style face representation.

        Returns a dict with:
        - blueprint_image: base64 encoded blueprint image
        - face_landmarks: simplified landmark data for animation
        - glow_regions: regions that should glow in the frontend
        - neural_lines: line data for neural network effect
        """
        img = Image.open(io.BytesIO(image_data))

        if img.mode != "RGB":
            img = img.convert("RGB")

        # Resize for processing
        max_size = 512
        ratio = min(max_size / img.width, max_size / img.height)
        if ratio < 1:
            new_size = (int(img.width * ratio), int(img.height * ratio))
            img = img.resize(new_size, Image.LANCZOS)

        # Generate blueprint
        blueprint = self._create_blueprint(img)

        # Extract edge data for animation
        edge_data = self._extract_edge_data(img)

        # Generate neural line paths
        neural_lines = self._generate_neural_lines(img.width, img.height)

        # Generate glow regions (areas of high detail)
        glow_regions = self._detect_glow_regions(img)

        # Encode blueprint
        buffered = io.BytesIO()
        blueprint.save(buffered, format="PNG")
        blueprint_b64 = f"data:image/png;base64,{base64.b64encode(buffered.getvalue()).decode()}"

        return {
            "blueprint_image": blueprint_b64,
            "dimensions": {"width": img.width, "height": img.height},
            "neural_lines": neural_lines,
            "glow_regions": glow_regions,
            "edge_density": edge_data["density"],
            "contour_points": edge_data["contour_points"],
        }

    def _create_blueprint(self, img: Image.Image) -> Image.Image:
        """Create blueprint-style image with cyan lines on dark background."""
        gray = ImageOps.grayscale(img)

        # Multi-layer edge detection
        edges_fine = gray.filter(ImageFilter.FIND_EDGES)
        edges_detail = gray.filter(ImageFilter.DETAIL)
        edges_contour = gray.filter(ImageFilter.CONTOUR)

        # Enhance edges
        edges_fine = ImageEnhance.Contrast(edges_fine).enhance(3.0)
        edges_contour = ImageEnhance.Contrast(edges_contour).enhance(2.0)

        # Create dark blueprint background
        blueprint = Image.new("RGB", gray.size, (3, 10, 30))

        # Blend edge layers with cyan tint
        fine_array = np.array(edges_fine, dtype=np.float32)
        contour_array = np.array(edges_contour, dtype=np.float32)

        # Combine edges
        combined = np.clip(fine_array * 0.6 + contour_array * 0.4, 0, 255)

        # Create cyan-colored edge image
        h, w = combined.shape
        cyan_image = np.zeros((h, w, 3), dtype=np.uint8)
        cyan_image[:, :, 0] = np.clip(combined * 0.05, 0, 30).astype(np.uint8)  # R - minimal
        cyan_image[:, :, 1] = np.clip(combined * 0.75, 0, 220).astype(np.uint8)  # G - strong
        cyan_image[:, :, 2] = np.clip(combined * 0.95, 0, 255).astype(np.uint8)  # B - brightest

        cyan_img = Image.fromarray(cyan_image)
        blueprint = Image.blend(blueprint, cyan_img, alpha=0.9)

        # Add grid overlay
        grid = Image.new("RGBA", blueprint.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(grid)

        grid_spacing = 30
        grid_color = (0, 200, 255, 10)

        for x in range(0, w, grid_spacing):
            draw.line([(x, 0), (x, h)], fill=grid_color, width=1)
        for y in range(0, h, grid_spacing):
            draw.line([(0, y), (w, y)], fill=grid_color, width=1)

        # Corner markers
        corner_size = 25
        corner_color = (0, 243, 255, 60)
        corners = [
            [(8, 8), (8 + corner_size, 8), (8, 8 + corner_size)],
            [(w - 8 - corner_size, 8), (w - 8, 8), (w - 8, 8 + corner_size)],
            [(8, h - 8 - corner_size), (8, h - 8), (8 + corner_size, h - 8)],
            [(w - 8, h - 8 - corner_size), (w - 8, h - 8), (w - 8 - corner_size, h - 8)],
        ]
        for pts in corners:
            draw.line([pts[0], pts[1]], fill=corner_color, width=2)
            draw.line([pts[0], pts[2]], fill=corner_color, width=2)

        # AURA branding
        try:
            draw.text((12, 12), "AURA PERSONA", fill=(0, 243, 255, 80))
            draw.text((12, h - 20), f"ID: {uuid.uuid4().hex[:8].upper()}", fill=(0, 243, 255, 60))
        except Exception:
            pass

        blueprint = Image.alpha_composite(blueprint.convert("RGBA"), grid).convert("RGB")
        blueprint = ImageEnhance.Contrast(blueprint).enhance(1.2)
        blueprint = ImageEnhance.Sharpness(blueprint).enhance(1.3)

        return blueprint

    def _extract_edge_data(self, img: Image.Image) -> Dict:
        """Extract edge density and contour points for animation."""
        gray = ImageOps.grayscale(img)
        edges = np.array(gray.filter(ImageFilter.FIND_EDGES))

        # Calculate edge density (0-1)
        density = float(np.mean(edges > 50) * 100)

        # Extract prominent contour points (simplified)
        threshold = np.percentile(edges, 90)
        points_y, points_x = np.where(edges > threshold)

        # Downsample points for performance
        step = max(1, len(points_x) // 200)
        contour_points = [
            [int(points_x[i]), int(points_y[i])]
            for i in range(0, len(points_x), step)
        ]

        return {
            "density": round(density, 2),
            "contour_points": contour_points[:200],
        }

    def _generate_neural_lines(self, width: int, height: int) -> List[Dict]:
        """Generate neural network-style connection lines for animation."""
        np.random.seed(42)
        num_nodes = 15
        nodes = [
            {"x": int(np.random.randint(20, width - 20)), "y": int(np.random.randint(20, height - 20))}
            for _ in range(num_nodes)
        ]

        lines = []
        for i in range(num_nodes):
            # Connect to 2-3 nearest neighbors
            distances = []
            for j in range(num_nodes):
                if i != j:
                    dx = nodes[i]["x"] - nodes[j]["x"]
                    dy = nodes[i]["y"] - nodes[j]["y"]
                    dist = (dx * dx + dy * dy) ** 0.5
                    distances.append((j, dist))
            distances.sort(key=lambda x: x[1])

            for j, dist in distances[:3]:
                if dist < max(width, height) * 0.5:
                    lines.append({
                        "start": nodes[i],
                        "end": nodes[j],
                        "opacity": round(max(0.1, 1.0 - dist / max(width, height)), 2),
                    })

        return lines

    def _detect_glow_regions(self, img: Image.Image) -> List[Dict]:
        """Detect regions of high detail that should glow in the persona."""
        gray = np.array(ImageOps.grayscale(img))

        # Divide into grid regions
        regions = []
        region_size = 64
        h, w = gray.shape

        for y in range(0, h, region_size):
            for x in range(0, w, region_size):
                region = gray[y:min(y + region_size, h), x:min(x + region_size, w)]
                detail = float(np.std(region))

                if detail > 40:
                    regions.append({
                        "x": x,
                        "y": y,
                        "width": min(region_size, w - x),
                        "height": min(region_size, h - y),
                        "intensity": round(min(1.0, detail / 80), 2),
                    })

        return regions

    def get_persona_state_config(self, state: PersonaState) -> Dict:
        """Get animation configuration for a persona state."""
        configs = {
            PersonaState.IDLE: {
                "breathing_rate": 3.0,
                "glow_pulse_rate": 4.0,
                "neural_activity": 0.2,
                "micro_motion_scale": 0.3,
                "line_opacity": 0.4,
            },
            PersonaState.LISTENING: {
                "breathing_rate": 2.5,
                "glow_pulse_rate": 2.0,
                "neural_activity": 0.5,
                "micro_motion_scale": 0.5,
                "line_opacity": 0.6,
            },
            PersonaState.THINKING: {
                "breathing_rate": 2.0,
                "glow_pulse_rate": 1.0,
                "neural_activity": 0.9,
                "micro_motion_scale": 0.7,
                "line_opacity": 0.8,
            },
            PersonaState.RESPONDING: {
                "breathing_rate": 2.5,
                "glow_pulse_rate": 1.5,
                "neural_activity": 0.6,
                "micro_motion_scale": 0.4,
                "line_opacity": 0.7,
            },
        }
        return configs.get(state, configs[PersonaState.IDLE])


# Singleton
persona_engine = PersonaEngine()
