import logging
import re
from typing import List, Tuple
from src.models.listing import PropertyListingDetail
from src.models.scores import LegalScore

logger = logging.getLogger(__name__)

class LegalAgent:
    """
    Agent responsible for performing legal due diligence on property listings.
    Evaluates certificate types (SHM, HGB, AJB, Girik), IMB/PBG building permits,
    and scans description texts for distressed sale, auction, dispute, or zoning red flags.
    """

    def __init__(self):
        logger.info("LegalAgent initialized.")

    def evaluate_legal(self, listing: PropertyListingDetail) -> LegalScore:
        """
        Evaluates the legal status of a property listing and produces a LegalScore (0-10).
        """
        logger.info(f"Evaluating legal due diligence for listing ID: {listing.id}")

        cert_str = (listing.certificate or "").strip().lower()
        desc_str = (listing.description or "").lower()
        title_str = (listing.title or "").lower()
        full_text = f"{title_str} {cert_str} {desc_str}"

        # ----------------------------------------------------
        # 1. CERTIFICATE TYPE SCORING & CLASSIFICATION
        # ----------------------------------------------------
        certificate_type, cert_score = self._evaluate_certificate(cert_str, full_text)

        # ----------------------------------------------------
        # 2. IMB / PBG BUILDING PERMIT CHECK
        # ----------------------------------------------------
        imb_verified, imb_score = self._evaluate_imb_pbg(cert_str, full_text)

        # ----------------------------------------------------
        # 3. RED FLAGS & RISK KEYWORD SCANNING
        # ----------------------------------------------------
        risk_flags, risk_score = self._scan_red_flags(full_text)

        # ----------------------------------------------------
        # 4. OVERALL LEGAL SCORE CALCULATION
        # ----------------------------------------------------
        # Weights: Certificate 45%, IMB/PBG 30%, Risk Red Flags 25%
        raw_legal_score = (cert_score * 0.45) + (imb_score * 0.30) + (risk_score * 0.25)
        overall_legal_score = min(10.0, max(0.0, raw_legal_score))

        # ----------------------------------------------------
        # 5. GENERATE LEGAL VERDICT SUMMARY
        # ----------------------------------------------------
        legal_verdict = self._generate_verdict(certificate_type, imb_verified, risk_flags, overall_legal_score)

        logger.info(
            f"Legal evaluation complete for {listing.id}: Score={overall_legal_score:.1f}, "
            f"Cert={certificate_type}, IMB={imb_verified}, Flags={len(risk_flags)}"
        )

        return LegalScore(
            legal_score=round(overall_legal_score, 1),
            certificate_type=certificate_type,
            certificate_score=round(cert_score, 1),
            imb_pbg_verified=imb_verified,
            risk_flags=risk_flags,
            legal_verdict=legal_verdict
        )

    def _evaluate_certificate(self, cert_str: str, full_text: str) -> Tuple[str, float]:
        """Classifies certificate type and assigns base score (0-10)."""
        if any(kw in cert_str or kw in full_text for kw in ["shm", "sertifikat hak milik", "hak milik"]):
            return "SHM", 10.0
        elif any(kw in cert_str or kw in full_text for kw in ["hgb", "hak guna bangunan"]):
            return "HGB", 7.5
        elif any(kw in cert_str or kw in full_text for kw in ["strata", "strata title", "hak milik atas satuan rumah susun"]):
            return "Strata Title", 8.0
        elif any(kw in cert_str or kw in full_text for kw in ["ppjb", "perjanjian pengikatan jual beli"]):
            return "PPJB", 5.0
        elif any(kw in cert_str or kw in full_text for kw in ["ajb", "akta jual beli"]):
            return "AJB", 4.0
        elif any(kw in cert_str or kw in full_text for kw in ["girik", "petok d", "letter c", "kikit"]):
            return "Girik / Letter C", 2.0
        else:
            return "Lainnya / Belum Ditentukan", 5.0

    def _evaluate_imb_pbg(self, cert_str: str, full_text: str) -> Tuple[bool, float]:
        """Checks for presence of IMB or PBG permitting."""
        pbg_keywords = ["imb", "pbg", "izin mendirikan bangunan", "persetujuan bangunan gedung", "ada imb", "ada pbg"]
        if any(kw in full_text for kw in pbg_keywords):
            return True, 10.0
        return False, 5.0

    def _scan_red_flags(self, full_text: str) -> Tuple[List[str], float]:
        """Scans description for legal risks and distress markers."""
        flags = []
        base_risk_score = 10.0

        # 1. Bank auction / distress sale
        if any(kw in full_text for kw in ["lelang", "kpknl", "sitaan bank", "over kredit bawah tangan"]):
            flags.append("Indikasi aset lelang / sitaan bank / over kredit tanpa otorisasi formal")
            base_risk_score -= 3.0

        # 2. Ownership dispute / inheritance
        if any(kw in full_text for kw in ["sengketa", "waris belum bagi", "sengketa lahan", "sengketa keluarga"]):
            flags.append("Potensi sengketa kepemilikan atau pembagian sengketa waris")
            base_risk_score -= 3.5

        # 3. KPR non-eligible / cash only due to doc issues
        if "tanpa sertifikat" in full_text or "surat belum ada" in full_text:
            flags.append("Dokumen belum lengkap / sertifikat belum terbit (Risiko KPR ditolak)")
            base_risk_score -= 3.0

        # 4. Zoning encumbrance
        if any(kw in full_text for kw in ["jalur hijau", "sempadan sungai", "jalur tol", "penggusuran"]):
            flags.append("Indikasi lokasi dalam zona pembatasan tata ruang / sengketa sempadan")
            base_risk_score -= 3.0

        risk_score = max(0.0, base_risk_score)
        return flags, risk_score

    def _generate_verdict(self, cert_type: str, imb_verified: bool, risk_flags: List[str], score: float) -> str:
        """Generates a concise Indonesian summary verdict for legal due diligence."""
        parts = []

        if cert_type == "SHM":
            parts.append("Status kepemilikan tertinggi (Sertifikat Hak Milik / SHM)")
        elif cert_type == "HGB":
            parts.append("Hak Guna Bangunan (HGB, perlu perhatikan masa berlaku)")
        elif cert_type == "Strata Title":
            parts.append("Kepemilikan Strata Title resmi")
        elif cert_type in ["AJB", "Girik / Letter C"]:
            parts.append(f"Kepemilikan masih berstatus {cert_type} (perlu biaya & proses peningkatan ke SHM)")
        else:
            parts.append("Status sertifikat perlu konfirmasi lanjutan ke penjual")

        if imb_verified:
            parts.append("Izin bangunan (IMB/PBG) tercantum dan verified")
        else:
            parts.append("IMB/PBG tidak disebutkan eksplisit (perlu dipastikan untuk KPR)")

        if risk_flags:
            parts.append(f"Perhatian: {len(risk_flags)} catatan risiko legal terdeteksi")

        verdict = ". ".join(parts) + "."
        return verdict
