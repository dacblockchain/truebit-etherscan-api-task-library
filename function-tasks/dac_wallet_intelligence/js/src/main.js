const fs = require('fs');

function buildActivityAnalytics(transactionCount, nftTransfers, totalCollections) {
    let activityLevel = 'LOW';

    if (transactionCount >= 1000) {
        activityLevel = 'HIGH';
    } else if (transactionCount >= 300) {
        activityLevel = 'MEDIUM';
    }

    let engagementType = 'CASUAL USER';

    if (transactionCount >= 1000) {
        engagementType = 'ADVANCED TESTNET USER';
    } else if (transactionCount >= 300) {
        engagementType = 'ACTIVE USER';
    }

    const nftParticipationRatio =
        transactionCount > 0
            ? Number((nftTransfers / transactionCount).toFixed(2))
            : 0;

    let diversityScore = 'LOW';

    if (totalCollections >= 10) {
        diversityScore = 'HIGH';
    } else if (totalCollections >= 5) {
        diversityScore = 'MEDIUM';
    }

    return {
        activityLevel,
        engagementType,
        nftParticipationRatio,
        diversityScore
    };
}

function buildPortfolioIntelligence(nativeBalance, collections) {
    const totalCollections = collections.length;

    const totalNFTs = collections.reduce(
        (sum, item) => sum + Number(item.amount || 0),
        0
    );

    const topCollection =
        collections.length > 0
            ? collections.reduce((top, item) =>
                Number(item.amount || 0) > Number(top.amount || 0)
                    ? item
                    : top
            )
            : null;

    const concentration =
        topCollection && totalNFTs > 0
            ? Number(((Number(topCollection.amount || 0) / totalNFTs) * 100).toFixed(2))
            : 0;

    let concentrationLevel = 'LOW';

    if (concentration >= 50) {
        concentrationLevel = 'HIGH';
    } else if (concentration >= 25) {
        concentrationLevel = 'MEDIUM';
    }

    let portfolioStyle = 'BALANCED';

    if (totalNFTs > 100 && totalCollections > 10) {
        portfolioStyle = 'NFT HEAVY';
    }

    let walletArchetype = 'STANDARD USER';

    if (nativeBalance >= 5 && totalNFTs > 100) {
        walletArchetype = 'ADVANCED ECOSYSTEM USER';
    }

    return {
        totalCollections,
        totalNFTs,
        topCollection,
        concentration: {
            percentage: concentration,
            level: concentrationLevel
        },
        portfolioStyle,
        walletArchetype
    };
}

function buildReputationScore(nativeBalance, transactionCount, totalCollections, totalNFTs) {
    let score = 0;

    if (transactionCount >= 1000) {
        score += 40;
    } else if (transactionCount >= 500) {
        score += 30;
    } else if (transactionCount >= 100) {
        score += 20;
    } else {
        score += 10;
    }

    if (totalCollections >= 10) {
        score += 25;
    } else if (totalCollections >= 5) {
        score += 15;
    } else {
        score += 5;
    }

    if (totalNFTs >= 200) {
        score += 20;
    } else if (totalNFTs >= 100) {
        score += 15;
    } else {
        score += 5;
    }

    if (nativeBalance >= 5) {
        score += 15;
    } else if (nativeBalance >= 1) {
        score += 10;
    } else {
        score += 5;
    }

    let reputationLevel = 'LOW';

    if (score >= 90) {
        reputationLevel = 'ELITE';
    } else if (score >= 75) {
        reputationLevel = 'HIGH';
    } else if (score >= 50) {
        reputationLevel = 'MEDIUM';
    }

    let trustProfile = 'STANDARD USER';

    if (transactionCount > 1000 && totalCollections > 10) {
        trustProfile = 'ADVANCED TESTNET PARTICIPANT';
    }

    let sybilRisk = 'HIGH';

    if (score >= 90) {
        sybilRisk = 'LOW';
    } else if (score >= 70) {
        sybilRisk = 'MEDIUM';
    }

    return {
        reputationScore: score,
        reputationLevel,
        trustProfile,
        sybilRisk
    };
}

function dacWalletIntelligence(input) {
    const wallet = input.wallet || '0xYourWalletAddress';

    const nativeBalance = Number(input.nativeBalance || 0);
    const transactionCount = Number(input.transactionCount || 0);
    const nftTransfers = Number(input.nftTransfers || 0);
    const collections = Array.isArray(input.collections) ? input.collections : [];

    const portfolio = buildPortfolioIntelligence(
        nativeBalance,
        collections
    );

    const activity = buildActivityAnalytics(
        transactionCount,
        nftTransfers,
        portfolio.totalCollections
    );

    const reputation = buildReputationScore(
        nativeBalance,
        transactionCount,
        portfolio.totalCollections,
        portfolio.totalNFTs
    );

    return {
        wallet,
        nativeBalance: {
            token: 'tDACC',
            balance: nativeBalance
        },
        metrics: {
            totalTransactions: transactionCount,
            nftTransfers,
            totalCollections: portfolio.totalCollections,
            totalNFTs: portfolio.totalNFTs
        },
        activityAnalytics: activity,
        portfolioIntelligence: portfolio,
        reputationScoring: reputation
    };
}

function runTask(input) {
    return dacWalletIntelligence(input);
}

const data = fs.readFileSync('input.txt', 'utf8');
const output = runTask(JSON.parse(data.trim()));

fs.writeFileSync(
    'output.txt',
    JSON.stringify(output)
);
