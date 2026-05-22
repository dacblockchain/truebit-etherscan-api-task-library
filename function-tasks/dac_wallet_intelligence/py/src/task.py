import json


def build_activity_analytics(transaction_count, nft_transfers, total_collections):
    """Build wallet activity analytics from transaction and NFT metrics."""

    activity_level = "LOW"

    if transaction_count >= 1000:
        activity_level = "HIGH"
    elif transaction_count >= 300:
        activity_level = "MEDIUM"

    engagement_type = "CASUAL USER"

    if transaction_count >= 1000:
        engagement_type = "ADVANCED TESTNET USER"
    elif transaction_count >= 300:
        engagement_type = "ACTIVE USER"

    nft_participation_ratio = (
        round(nft_transfers / transaction_count, 2)
        if transaction_count > 0
        else 0
    )

    diversity_score = "LOW"

    if total_collections >= 10:
        diversity_score = "HIGH"
    elif total_collections >= 5:
        diversity_score = "MEDIUM"

    return {
        "activityLevel": activity_level,
        "engagementType": engagement_type,
        "nftParticipationRatio": nft_participation_ratio,
        "diversityScore": diversity_score,
    }


def build_portfolio_intelligence(native_balance, collections):
    """Build NFT portfolio intelligence from resolved collection balances."""

    total_collections = len(collections)

    total_nfts = sum(
        int(item.get("amount", 0))
        for item in collections
    )

    top_collection = None

    if collections:
        top_collection = max(
            collections,
            key=lambda item: int(item.get("amount", 0))
        )

    concentration = (
        round((int(top_collection.get("amount", 0)) / total_nfts) * 100, 2)
        if top_collection and total_nfts > 0
        else 0
    )

    concentration_level = "LOW"

    if concentration >= 50:
        concentration_level = "HIGH"
    elif concentration >= 25:
        concentration_level = "MEDIUM"

    portfolio_style = "BALANCED"

    if total_nfts > 100 and total_collections > 10:
        portfolio_style = "NFT HEAVY"

    wallet_archetype = "STANDARD USER"

    if native_balance >= 5 and total_nfts > 100:
        wallet_archetype = "ADVANCED ECOSYSTEM USER"

    return {
        "totalCollections": total_collections,
        "totalNFTs": total_nfts,
        "topCollection": top_collection,
        "concentration": {
            "percentage": concentration,
            "level": concentration_level
        },
        "portfolioStyle": portfolio_style,
        "walletArchetype": wallet_archetype,
    }


def build_reputation_score(native_balance, transaction_count, total_collections, total_nfts):
    """Build simple wallet reputation score and Sybil-risk profile."""

    score = 0

    if transaction_count >= 1000:
        score += 40
    elif transaction_count >= 500:
        score += 30
    elif transaction_count >= 100:
        score += 20
    else:
        score += 10

    if total_collections >= 10:
        score += 25
    elif total_collections >= 5:
        score += 15
    else:
        score += 5

    if total_nfts >= 200:
        score += 20
    elif total_nfts >= 100:
        score += 15
    else:
        score += 5

    if native_balance >= 5:
        score += 15
    elif native_balance >= 1:
        score += 10
    else:
        score += 5

    reputation_level = "LOW"

    if score >= 90:
        reputation_level = "ELITE"
    elif score >= 75:
        reputation_level = "HIGH"
    elif score >= 50:
        reputation_level = "MEDIUM"

    trust_profile = "STANDARD USER"

    if transaction_count > 1000 and total_collections > 10:
        trust_profile = "ADVANCED TESTNET PARTICIPANT"

    sybil_risk = "HIGH"

    if score >= 90:
        sybil_risk = "LOW"
    elif score >= 70:
        sybil_risk = "MEDIUM"

    return {
        "reputationScore": score,
        "reputationLevel": reputation_level,
        "trustProfile": trust_profile,
        "sybilRisk": sybil_risk,
    }


def dac_wallet_intelligence(input_data):
    """Generate DAC wallet intelligence from pre-fetched explorer metrics."""

    wallet = input_data.get("wallet", "0xYourWalletAddress")

    native_balance = float(input_data.get("nativeBalance", 0))
    transaction_count = int(input_data.get("transactionCount", 0))
    nft_transfers = int(input_data.get("nftTransfers", 0))

    collections = input_data.get("collections", [])

    portfolio = build_portfolio_intelligence(
        native_balance,
        collections
    )

    activity = build_activity_analytics(
        transaction_count,
        nft_transfers,
        portfolio["totalCollections"]
    )

    reputation = build_reputation_score(
        native_balance,
        transaction_count,
        portfolio["totalCollections"],
        portfolio["totalNFTs"]
    )

    return {
        "wallet": wallet,
        "nativeBalance": {
            "token": "tDACC",
            "balance": native_balance
        },
        "metrics": {
            "totalTransactions": transaction_count,
            "nftTransfers": nft_transfers,
            "totalCollections": portfolio["totalCollections"],
            "totalNFTs": portfolio["totalNFTs"]
        },
        "activityAnalytics": activity,
        "portfolioIntelligence": portfolio,
        "reputationScoring": reputation
    }


def run_task(input_data):
    """Run DAC wallet intelligence task."""
    return dac_wallet_intelligence(input_data)


def main():
    """Read input.txt, process wallet intelligence, and write output.txt."""

    try:
        with open("input.txt", "r") as file:
            input_string = file.read().strip()
    except FileNotFoundError:
        print("Error: The file 'input.txt' does not exist.")
        return
    except Exception as e:
        print(f"An error occurred while reading 'input.txt': {e}")
        return

    try:
        output_data = run_task(json.loads(input_string))
        output_string = json.dumps(output_data)
    except Exception as e:
        print(f"An error occurred while processing the input: {e}")
        return

    try:
        with open("output.txt", "w") as file:
            file.write(output_string)
    except Exception as e:
        print(f"An error occurred while writing to 'output.txt': {e}")


if __name__ == "__main__":
    main()
