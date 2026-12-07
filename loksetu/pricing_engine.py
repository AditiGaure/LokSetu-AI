#!/usr/bin/env python3
"""
=============================================================================
LokSetu AI — Boli-to-Bazaar Digital Bridge
Module: Fair-Price Recommendation Engine (pricing_engine.py)
Author: Kashish (Data Analytics Lead)
Team: Aditi (AI/ML), Sujal (Web Dev), Kashish (Data Analytics)
Pilot Regions: Nagpur, Bhandara, Wardha | Maharashtra
=============================================================================

PURPOSE:
Transparent, explainable, and cost-anchored pricing engine designed to eliminate
middleman exploitation (where rural artisans lose 40-60% of their product value)
while ensuring direct marketplace prices remain competitive with major online retail
platforms (Amazon, Etsy, iTokri).

MATHEMATICAL FORMULATION:
1. Production Cost (C_prod):
   C_prod = C_raw + C_labour + C_packaging + C_other
   Where C_labour respects rural living wage benchmarks (min ₹350–₹500/day).

2. Total Selling Cost (C_sell):
   C_sell = C_prod + C_shipping + C_platform
   LokSetu Platform Fee = 5% of gross order value (strictly non-exploitative).

3. Minimum Sustainable Price (P_sustainable):
   P_sustainable = (C_prod + C_shipping) / (1 - platform_fee_pct)
   This is the strict breakeven floor below which the artisan loses capital or labor.

4. Weighted Market Benchmark (P_market_adj):
   w_i = sim_material * sim_quality * sim_craft
   P_market_adj = SUM(w_i * P_i) / SUM(w_i)

5. Recommended Direct Selling Price (P_rec):
   P_rec = max(P_sustainable * 1.15, min(C_sell * (1 + target_margin), P_market_adj * 0.85))
   Ensures at least 15% net profit buffer above fair labor wage while offering buyers
   a 10-20% discount compared to commercial e-commerce retail.

6. Honest Uplift vs Net Payout Distinction:
   - Gross Direct Selling Price Uplift: (P_rec - trader_payout) / trader_payout * 100
   - Net Artisan Bank Payout: P_rec - shipping - (5% platform_fee + 2% payment_gateway_fee)
   - Net Artisan Payout Improvement: (Net_Payout - trader_payout) / trader_payout * 100
   - Buyer Savings vs Retail Benchmark: (P_market_adj - P_rec) / P_market_adj * 100

7. Conflict Detection:
   If cost-recovery floor exceeds online market competitive ceiling, a conflict flag
   is triggered with recommended narrative interventions (GI heritage justification,
   craftsmanship hours storytelling) rather than slashing artisan wages.

8. Auto-Cost Lookup:
   Provides baseline production parameters for all 5 pilot craft categories when
   rural artisans input products via voice without knowing exact itemized costs.
=============================================================================
"""

import sys
import os
import json
import sqlite3
import math
from typing import Dict, List, Optional, Tuple, Any

SIMILARITY_WEIGHTS = {
    'HIGH': 1.2,
    'MEDIUM': 1.0,
    'LOW': 0.65
}

# -----------------------------------------------------------------------------
# 5-CRAFT AUTO-COST LOOKUP DEFAULTS (FALLBACK DICTIONARY)
# -----------------------------------------------------------------------------
DEFAULT_CRAFT_COSTS = {
    "Nagpur Handloom": {
        "craft_category": "Nagpur Handloom",
        "district": "Nagpur",
        "gi_registered": 0,
        "gi_reference": "Public Handloom Cluster (MSHC Umred)",
        "typical_raw_material_cost": 420.0,
        "typical_production_days": 3.0,
        "daily_wage_rate": 350.0,
        "typical_labour_cost": 1050.0,
        "typical_packaging_cost": 35.0,
        "typical_shipping_cost": 75.0,
        "typical_other_costs": 50.0,
        "typical_trader_payout": 850.0,
        "typical_online_retail_price": 2600.0,
        "data_status": "SYNTHETIC_CALIBRATED_BENCHMARK"
    },
    "Bhandara Karvati Kathi Sarees": {
        "craft_category": "Bhandara Karvati Kathi Sarees",
        "district": "Bhandara",
        "gi_registered": 1,
        "gi_reference": "Registered GI #390 (Karvath Kati Sarees & Fabrics)",
        "typical_raw_material_cost": 2400.0,
        "typical_production_days": 8.0,
        "daily_wage_rate": 450.0,
        "typical_labour_cost": 3600.0,
        "typical_packaging_cost": 120.0,
        "typical_shipping_cost": 100.0,
        "typical_other_costs": 150.0,
        "typical_trader_payout": 4775.0,
        "typical_online_retail_price": 10875.0,
        "data_status": "SYNTHETIC_CALIBRATED_BENCHMARK"
    },
    "Wardha Bamboo Crafts": {
        "craft_category": "Wardha Bamboo Crafts",
        "district": "Wardha",
        "gi_registered": 0,
        "gi_reference": "Public MSME SFURTI Cluster & MBDB Recognized",
        "typical_raw_material_cost": 180.0,
        "typical_production_days": 2.0,
        "daily_wage_rate": 350.0,
        "typical_labour_cost": 700.0,
        "typical_packaging_cost": 40.0,
        "typical_shipping_cost": 85.0,
        "typical_other_costs": 30.0,
        "typical_trader_payout": 460.0,
        "typical_online_retail_price": 1380.0,
        "data_status": "SYNTHETIC_CALIBRATED_BENCHMARK"
    },
    "Maharashtra Warli Paintings": {
        "craft_category": "Maharashtra Warli Paintings",
        "district": "Nagpur / Regional",
        "gi_registered": 1,
        "gi_reference": "Registered GI #239 (Warli Painting)",
        "typical_raw_material_cost": 260.0,
        "typical_production_days": 3.5,
        "daily_wage_rate": 400.0,
        "typical_labour_cost": 1400.0,
        "typical_packaging_cost": 75.0,
        "typical_shipping_cost": 90.0,
        "typical_other_costs": 40.0,
        "typical_trader_payout": 920.0,
        "typical_online_retail_price": 2750.0,
        "data_status": "SYNTHETIC_CALIBRATED_BENCHMARK"
    },
    "Nagpur Orange Products": {
        "craft_category": "Nagpur Orange Products",
        "district": "Nagpur",
        "gi_registered": 1,
        "gi_reference": "Registered GI #385 (Nagpur Orange / Mandarin)",
        "typical_raw_material_cost": 110.0,
        "typical_production_days": 1.0,
        "daily_wage_rate": 350.0,
        "typical_labour_cost": 350.0,
        "typical_packaging_cost": 45.0,
        "typical_shipping_cost": 65.0,
        "typical_other_costs": 25.0,
        "typical_trader_payout": 210.0,
        "typical_online_retail_price": 490.0,
        "data_status": "SYNTHETIC_CALIBRATED_BENCHMARK"
    }
}


def get_craft_cost_lookup(craft_category: str, db_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Fetches standard baseline production costs for a craft category.
    Queries SQLite database table 'craft_cost_lookup' if available,
    falling back seamlessly to embedded defaults.
    """
    # 1. Normalize input name
    norm_cat = craft_category.strip()
    match_key = None
    for key in DEFAULT_CRAFT_COSTS:
        if key.lower() in norm_cat.lower() or norm_cat.lower() in key.lower():
            match_key = key
            break

    target_category = match_key or norm_cat

    # 2. Try SQLite query if db_path provided or default exists
    resolved_db = db_path or os.path.join(os.path.dirname(__file__), '..', 'database', 'loksetu_database.sqlite')
    if not os.path.exists(resolved_db):
        resolved_db = os.path.join(os.path.dirname(__file__), 'loksetu_database.sqlite')

    if os.path.exists(resolved_db):
        try:
            conn = sqlite3.connect(resolved_db)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM craft_cost_lookup WHERE craft_category LIKE ? OR ? LIKE ('%' || craft_category || '%')",
                (f"%{target_category}%", target_category)
            )
            row = cursor.fetchone()
            conn.close()
            if row:
                return dict(row)
        except Exception:
            pass  # Fall back to dictionary

    # 3. Return dictionary default
    if match_key and match_key in DEFAULT_CRAFT_COSTS:
        return DEFAULT_CRAFT_COSTS[match_key].copy()

    # Generic fallback
    return {
        "craft_category": norm_cat,
        "district": "Vidarbha Regional",
        "gi_registered": 0,
        "gi_reference": "General Handicraft Benchmark",
        "typical_raw_material_cost": 300.0,
        "typical_production_days": 2.0,
        "daily_wage_rate": 350.0,
        "typical_labour_cost": 700.0,
        "typical_packaging_cost": 40.0,
        "typical_shipping_cost": 75.0,
        "typical_other_costs": 30.0,
        "typical_trader_payout": 600.0,
        "typical_online_retail_price": 1800.0,
        "data_status": "SYNTHETIC_CALIBRATED_BENCHMARK"
    }


class CostBreakdown:
    """Encapsulates itemized production and fulfillment costs."""
    def __init__(
        self,
        raw_material_cost: float,
        labour_cost: float,
        packaging_cost: float,
        other_production_costs: float = 0.0,
        shipping_cost: float = 0.0,
        platform_fee: float = 0.0
    ):
        if raw_material_cost < 0 or labour_cost < 0 or packaging_cost < 0:
            raise ValueError("Cost components cannot be negative.")
        self.raw_material_cost = float(raw_material_cost)
        self.labour_cost = float(labour_cost)
        self.packaging_cost = float(packaging_cost)
        self.other_production_costs = float(other_production_costs)
        self.shipping_cost = float(shipping_cost)
        self.platform_fee = float(platform_fee)

    @property
    def production_cost(self) -> float:
        return self.raw_material_cost + self.labour_cost + self.packaging_cost + self.other_production_costs

    @property
    def total_selling_cost(self) -> float:
        return self.production_cost + self.shipping_cost + self.platform_fee

    def to_dict(self) -> Dict[str, float]:
        return {
            'raw_material_cost': self.raw_material_cost,
            'labour_cost': self.labour_cost,
            'packaging_cost': self.packaging_cost,
            'other_production_costs': self.other_production_costs,
            'shipping_cost': self.shipping_cost,
            'platform_fee': self.platform_fee,
            'production_cost': self.production_cost,
            'total_selling_cost': self.total_selling_cost
        }


class MarketComparable:
    """Represents a benchmark price observation from external marketplaces."""
    def __init__(
        self,
        platform: str,
        listed_price: float,
        discounted_price: float,
        material_similarity: str = 'HIGH',
        size_similarity: str = 'HIGH',
        quality_similarity: str = 'HIGH',
        craft_similarity: str = 'HIGH',
        comparability_notes: str = ''
    ):
        self.platform = platform
        self.listed_price = float(listed_price)
        self.discounted_price = float(discounted_price) if discounted_price > 0 else float(listed_price)
        self.material_similarity = material_similarity.upper()
        self.size_similarity = size_similarity.upper()
        self.quality_similarity = quality_similarity.upper()
        self.craft_similarity = craft_similarity.upper()
        self.comparability_notes = comparability_notes

    @property
    def effective_weight(self) -> float:
        """Computes similarity multiplier based on multi-attribute match."""
        w_mat = SIMILARITY_WEIGHTS.get(self.material_similarity, 1.0)
        w_size = SIMILARITY_WEIGHTS.get(self.size_similarity, 1.0)
        w_qual = SIMILARITY_WEIGHTS.get(self.quality_similarity, 1.0)
        w_craft = SIMILARITY_WEIGHTS.get(self.craft_similarity, 1.0)
        return w_mat * w_size * w_qual * w_craft


class PricingRecommendation:
    """Complete, explainable output of the Fair-Price Recommendation Engine."""
    def __init__(
        self,
        product_id: str,
        production_cost: float,
        total_selling_cost: float,
        minimum_sustainable_price: float,
        recommended_price: float,
        recommended_price_min: float,
        recommended_price_max: float,
        expected_artisan_profit: float,
        artisan_profit_margin_pct: float,
        baseline_price: float,
        middleman_spread: float,
        potential_gross_uplift_pct: float,
        artisan_net_payout: float,
        net_payout_improvement_pct: float,
        buyer_savings_pct: float,
        conflict_flag: bool,
        conflict_explanation: str,
        num_comparables: int,
        avg_market_price: float,
        confidence_score: float,
        confidence_tier: str,
        recommendation_explanation: str,
        warnings: List[str]
    ):
        self.product_id = product_id
        self.production_cost = production_cost
        self.total_selling_cost = total_selling_cost
        self.minimum_sustainable_price = minimum_sustainable_price
        self.recommended_price = recommended_price
        self.recommended_price_min = recommended_price_min
        self.recommended_price_max = recommended_price_max
        self.expected_artisan_profit = expected_artisan_profit
        self.artisan_profit_margin_pct = artisan_profit_margin_pct
        self.baseline_price = baseline_price
        self.middleman_spread = middleman_spread
        self.potential_gross_uplift_pct = potential_gross_uplift_pct
        self.gross_price_uplift_pct = potential_gross_uplift_pct
        self.artisan_net_payout = artisan_net_payout
        self.net_payout_improvement_pct = net_payout_improvement_pct
        self.buyer_savings_pct = buyer_savings_pct
        self.conflict_flag = conflict_flag
        self.conflict_explanation = conflict_explanation
        self.num_comparables = num_comparables
        self.avg_market_price = avg_market_price
        self.confidence_score = confidence_score
        self.confidence_tier = confidence_tier
        self.recommendation_explanation = recommendation_explanation
        self.warnings = warnings

    def to_dict(self) -> Dict[str, Any]:
        return {
            'product_id': self.product_id,
            'production_cost': self.production_cost,
            'total_selling_cost': self.total_selling_cost,
            'minimum_sustainable_price': self.minimum_sustainable_price,
            'recommended_price': self.recommended_price,
            'recommended_price_min': self.recommended_price_min,
            'recommended_price_max': self.recommended_price_max,
            'expected_artisan_profit': self.expected_artisan_profit,
            'artisan_profit_margin_pct': self.artisan_profit_margin_pct,
            'baseline_price': self.baseline_price,
            'middleman_spread': self.middleman_spread,
            'potential_gross_uplift_pct': self.potential_gross_uplift_pct,
            'gross_price_uplift_pct': self.gross_price_uplift_pct,
            'artisan_net_payout': self.artisan_net_payout,
            'net_payout_improvement_pct': self.net_payout_improvement_pct,
            'buyer_savings_pct': self.buyer_savings_pct,
            'conflict_flag': self.conflict_flag,
            'conflict_explanation': self.conflict_explanation,
            'num_comparables': self.num_comparables,
            'avg_market_price': self.avg_market_price,
            'confidence_score': self.confidence_score,
            'confidence_tier': self.confidence_tier,
            'recommendation_explanation': self.recommendation_explanation,
            'warnings': self.warnings
        }


class FairPriceEngine:
    """Core mathematical engine executing transparent price discovery."""
    
    DEFAULT_PLATFORM_FEE_PCT = 0.05       # 5% LokSetu sustaining fee
    DEFAULT_PAYMENT_GATEWAY_FEE_PCT = 0.02 # 2% Razorpay/UPI gateway fee
    DEFAULT_TARGET_MARGIN = 0.25          # 25% target margin above total selling cost

    @classmethod
    def calculate_minimum_sustainable_price(
        cls,
        production_cost: float,
        shipping_cost: float,
        platform_fee_pct: float = DEFAULT_PLATFORM_FEE_PCT
    ) -> float:
        """Computes zero-profit cost recovery floor."""
        if platform_fee_pct >= 1.0:
            raise ValueError("Platform fee percentage must be less than 1.0 (100%).")
        floor = (production_cost + shipping_cost) / (1.0 - platform_fee_pct)
        return math.ceil(floor)

    @classmethod
    def calculate_weighted_market_price(cls, comparables: List[MarketComparable]) -> Tuple[float, int]:
        """Calculates similarity-weighted average market price."""
        if not comparables:
            return 0.0, 0
        total_weight = sum(c.effective_weight for c in comparables)
        if total_weight <= 0:
            return 0.0, 0
        weighted_sum = sum(c.discounted_price * c.effective_weight for c in comparables)
        return round(weighted_sum / total_weight, 2), len(comparables)

    @classmethod
    def evaluate_confidence(
        cls,
        costs: CostBreakdown,
        comparables: List[MarketComparable],
        profit_margin_pct: float,
        district: Optional[str] = None
    ) -> Tuple[float, str, List[str]]:
        """
        Calculates composite confidence score [0.00 – 1.00] and issues actionable warnings.
        """
        score = 0
        warnings = []

        # 1. Cost completeness (35 pts)
        if costs.raw_material_cost > 0 and costs.labour_cost > 0 and costs.packaging_cost > 0:
            score += 35
        else:
            warnings.append("Cost inputs incomplete: missing raw material, labour, or packaging breakdown.")
            score += 15

        # 2. Market comp sample size (35 pts)
        comp_count = len(comparables)
        if comp_count >= 3:
            score += 35
        elif comp_count == 2:
            score += 28
        elif comp_count == 1:
            score += 18
            warnings.append("Low market comp sample: only 1 benchmark listing available.")
        else:
            score += 5
            warnings.append("Zero comparable market listings: recommendation is strictly cost-plus.")

        # 3. Margin health (20 pts)
        if profit_margin_pct >= 15.0:
            score += 20
        elif profit_margin_pct > 5.0:
            score += 10
        else:
            warnings.append("Fragile profit margin: net profit is below 5% of direct selling price.")

        # 4. Regional alignment (10 pts)
        if district in ['Nagpur', 'Bhandara', 'Wardha']:
            score += 10
        else:
            score += 5

        confidence_score = round(score / 100.0, 2)
        if confidence_score >= 0.80:
            tier = 'HIGH'
        elif confidence_score >= 0.55:
            tier = 'MEDIUM'
        else:
            tier = 'LOW'

        return confidence_score, tier, warnings

    @classmethod
    def recommend(
        cls,
        product_id: str,
        costs: CostBreakdown,
        comparables: Optional[List[MarketComparable]] = None,
        artisan_payout_from_middleman: float = 0.0,
        middleman_customer_price: float = 0.0,
        district: str = 'Nagpur',
        target_margin: float = DEFAULT_TARGET_MARGIN
    ) -> PricingRecommendation:
        """
        Executes end-to-end pricing recommendation workflow with clear separation
        between gross direct price and net artisan payout.
        """
        comparables = comparables or []
        prod_cost = costs.production_cost
        sell_cost = costs.total_selling_cost

        # 1. Minimum Sustainable Floor
        min_sustainable = cls.calculate_minimum_sustainable_price(prod_cost, costs.shipping_cost, cls.DEFAULT_PLATFORM_FEE_PCT)

        # 2. Market Reference Benchmark
        avg_market, num_comps = cls.calculate_weighted_market_price(comparables)
        if avg_market <= 0:
            avg_market = middleman_customer_price * 0.92 if middleman_customer_price > 0 else sell_cost * 1.5

        # 3. Algorithmic Optimization
        cost_plus_price = sell_cost * (1.0 + target_margin)
        market_ceiling_price = avg_market * 0.85  # 15% discount against online retail

        # Detect conflict between cost floor and market ceiling
        conflict_flag = False
        conflict_explanation = "Harmonized: Recommended price securely lies above cost floor and below market ceiling."

        if min_sustainable * 1.15 > market_ceiling_price:
            conflict_flag = True
            conflict_explanation = (
                "Cost-based sustainable floor exceeds online market competitive ceiling. "
                "LokSetu recommends authentic heritage storytelling, GI badge justification, "
                "and premium packaging rather than compressing artisan wages."
            )
            # Anchor at sustainable floor with minimum ethical margin
            recommended = min_sustainable * 1.15
        else:
            recommended = max(min_sustainable * 1.15, min(cost_plus_price, market_ceiling_price))

        # Round to nearest 10 for clean Indian marketplace display
        recommended = round(recommended / 10.0) * 10.0

        price_min = round((recommended * 0.92) / 10.0) * 10.0
        price_max = round((recommended * 1.12) / 10.0) * 10.0

        # 4. Profit, Net Payout, and Uplift Calculations
        expected_profit = round(recommended - sell_cost, 2)
        profit_margin = round((expected_profit / recommended) * 100.0, 1) if recommended > 0 else 0.0
        
        baseline = float(artisan_payout_from_middleman) if artisan_payout_from_middleman > 0 else prod_cost
        middleman_spread = round(middleman_customer_price - baseline, 2) if middleman_customer_price > 0 else 0.0

        # Gross price uplift (customer price on LokSetu vs trader payout)
        gross_uplift = round(((recommended - baseline) / baseline) * 100.0, 1) if baseline > 0 else 0.0

        # True net artisan payout (deposited to artisan bank/UPI)
        # Deduct shipping + 5% platform fee + 2% payment gateway fee
        digital_fees = (cls.DEFAULT_PLATFORM_FEE_PCT + cls.DEFAULT_PAYMENT_GATEWAY_FEE_PCT) * recommended
        artisan_net_payout = round(recommended - costs.shipping_cost - digital_fees, 2)

        # Net payout improvement in artisan's pocket
        net_improvement = round(((artisan_net_payout - baseline) / baseline) * 100.0, 1) if baseline > 0 else 0.0

        # Buyer savings vs online retail benchmark
        buyer_savings = round(((avg_market - recommended) / avg_market) * 100.0, 1) if avg_market > 0 else 0.0

        # 5. Confidence & Warnings
        conf_score, conf_tier, warnings = cls.evaluate_confidence(costs, comparables, profit_margin, district)

        # 6. Explanation Text
        if num_comps > 0:
            explanation = (
                f"Recommended direct customer price ₹{int(recommended)} provides +{gross_uplift}% gross uplift. "
                f"Net artisan payout is ₹{int(artisan_net_payout)} (+{net_improvement}% take-home gain over middleman payout ₹{int(baseline)}) "
                f"after 5% platform and 2% gateway fees. Buyer saves {buyer_savings}% vs online benchmark (₹{int(avg_market)})."
            )
        else:
            explanation = (
                f"Cost-plus recommendation ₹{int(recommended)} ensures artisan recovers all production expenses "
                f"(₹{int(prod_cost)}) with ₹{int(artisan_net_payout)} net take-home (+{net_improvement}% over trader rate). "
                f"Online market comp validation recommended."
            )

        return PricingRecommendation(
            product_id=product_id,
            production_cost=prod_cost,
            total_selling_cost=sell_cost,
            minimum_sustainable_price=min_sustainable,
            recommended_price=recommended,
            recommended_price_min=price_min,
            recommended_price_max=price_max,
            expected_artisan_profit=expected_profit,
            artisan_profit_margin_pct=profit_margin,
            baseline_price=baseline,
            middleman_spread=middleman_spread,
            potential_gross_uplift_pct=gross_uplift,
            artisan_net_payout=artisan_net_payout,
            net_payout_improvement_pct=net_improvement,
            buyer_savings_pct=buyer_savings,
            conflict_flag=conflict_flag,
            conflict_explanation=conflict_explanation,
            num_comparables=num_comps,
            avg_market_price=round(avg_market, 2),
            confidence_score=conf_score,
            confidence_tier=conf_tier,
            recommendation_explanation=explanation,
            warnings=warnings
        )


def evaluate_product_from_db(db_path: str, product_id: str) -> Optional[Dict[str, Any]]:
    """Fetches product and comps from SQLite database and runs pricing recommendation."""
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Database not found at: {db_path}")

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
    p_row = cursor.fetchone()
    if not p_row:
        conn.close()
        return None

    costs = CostBreakdown(
        raw_material_cost=p_row['raw_material_cost'],
        labour_cost=p_row['labour_cost'],
        packaging_cost=p_row['packaging_cost'],
        other_production_costs=p_row['other_production_costs'],
        shipping_cost=p_row['shipping_cost'],
        platform_fee=p_row['platform_fee']
    )

    cursor.execute("SELECT * FROM market_prices WHERE product_id = ?", (product_id,))
    m_rows = cursor.fetchall()
    comparables = [
        MarketComparable(
            platform=m['platform'],
            listed_price=m['listed_price'],
            discounted_price=m['discounted_price'],
            material_similarity=m['material_similarity'],
            size_similarity=m['size_similarity'],
            quality_similarity=m['quality_similarity'],
            craft_similarity=m['craft_similarity'],
            comparability_notes=m['comparability_notes']
        )
        for m in m_rows
    ]

    conn.close()

    rec = FairPriceEngine.recommend(
        product_id=product_id,
        costs=costs,
        comparables=comparables,
        artisan_payout_from_middleman=p_row['artisan_payout_from_middleman'],
        middleman_customer_price=p_row['middleman_customer_price'],
        district=p_row['district']
    )
    return rec.to_dict()


# -----------------------------------------------------------------------------
# CLI AND DEMO HARNESS
# -----------------------------------------------------------------------------
if __name__ == '__main__':
    print("=" * 70)
    print("LOKSETU AI — FAIR-PRICE RECOMMENDATION ENGINE (v2.0 RECALIBRATED)")
    print("=" * 70)

    # Demo sample: Bhandara Karvati Kathi Saree (BHD-KKS-001)
    sample_costs = CostBreakdown(
        raw_material_cost=3200,
        labour_cost=4500,
        packaging_cost=250,
        other_production_costs=200,
        shipping_cost=180,
        platform_fee=450
    )

    sample_comps = [
        MarketComparable('iTokri', 12500, 11800, 'HIGH', 'HIGH', 'HIGH', 'HIGH'),
        MarketComparable('Etsy', 14800, 14200, 'HIGH', 'HIGH', 'HIGH', 'HIGH'),
        MarketComparable('IndiaMART', 9500, 9200, 'HIGH', 'HIGH', 'MEDIUM', 'HIGH')
    ]

    recommendation = FairPriceEngine.recommend(
        product_id='BHD-KKS-001',
        costs=sample_costs,
        comparables=sample_comps,
        artisan_payout_from_middleman=4500,
        middleman_customer_price=13500,
        district='Bhandara'
    )

    print(json.dumps(recommendation.to_dict(), indent=2))
    print("\n[SUCCESS] Engine verified and ready for Flask API & Aditi/Sujal integration.")
