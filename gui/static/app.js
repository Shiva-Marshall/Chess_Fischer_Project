(() => {
  const FILES = ["a", "b", "c", "d", "e", "f", "g", "h"];
  const PIECE_SVGS = {
    P: `<svg viewBox="0 0 45 45"><path d="M22.5 9c-2.21 0-4 1.79-4 4 0 .89.29 1.71.78 2.38C17.33 16.5 16 18.59 16 21c0 2.03.94 3.84 2.41 5.03-3 1.06-7.41 5.55-7.41 13.47h23c0-7.92-4.41-12.41-7.41-13.47 1.47-1.19 2.41-3 2.41-5.03 0-2.41-1.33-4.5-3.28-5.62.49-.67.78-1.49.78-2.38 0-2.21-1.79-4-4-4z" fill="#fff" stroke="#1b1b1b" stroke-width="1.6" stroke-linecap="round"/></svg>`,
    p: `<svg viewBox="0 0 45 45"><path d="M22.5 9c-2.21 0-4 1.79-4 4 0 .89.29 1.71.78 2.38C17.33 16.5 16 18.59 16 21c0 2.03.94 3.84 2.41 5.03-3 1.06-7.41 5.55-7.41 13.47h23c0-7.92-4.41-12.41-7.41-13.47 1.47-1.19 2.41-3 2.41-5.03 0-2.41-1.33-4.5-3.28-5.62.49-.67.78-1.49.78-2.38 0-2.21-1.79-4-4-4z" fill="#1e1e22" stroke="#0d0d0f" stroke-width="1.6" stroke-linecap="round"/></svg>`,
    R: `<svg viewBox="0 0 45 45"><g fill="#fff" fill-rule="evenodd" stroke="#1b1b1b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M9 39h27v-3H9v3zM12 36v-4h21v4H12zM11 14V9h4v2h5V9h5v2h5V9h4v5" stroke-linecap="butt"/><path d="M34 14l-3 3H14l-3-3"/><path d="M31 17v12.5H14V17" stroke-linecap="butt"/><path d="M31 29.5l1.5 2.5h-20l1.5-2.5"/><path d="M11 14h23" fill="none"/></g></svg>`,
    r: `<svg viewBox="0 0 45 45"><g fill="#1e1e22" fill-rule="evenodd" stroke="#0d0d0f" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M9 39h27v-3H9v3zM12.5 32l1.5-2.5h17l1.5 2.5h-20zM12 36v-4h21v4H12z" stroke-linecap="butt"/><path d="M14 29.5v-13h17v13H14z" stroke-linecap="butt"/><path d="M14 16.5L11 14h23l-3 2.5H14zM11 14V9h4v2h5V9h5v2h5V9h4v5H11z" stroke-linecap="butt"/><path d="M12 35.5h21M13 31.5h19M14 29.5h17M14 16.5h17M11 14h23" fill="none" stroke="#ececec" stroke-width="1"/></g></svg>`,
    N: `<svg viewBox="0 0 45 45"><g fill="none" fill-rule="evenodd" stroke="#1b1b1b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10c10.5 1 16.5 8 16 29H15c0-9 10-6.5 8-21" fill="#fff"/><path d="M24 18c.38 2.91-5.55 7.37-8 9-3 2-2.82 4.34-5 4-1.042-.94 1.41-3.04 0-3-1 0 .19 1.23-1 2-1 0-4.003 1-4-4 0-2 6-12 6-12s1.89-1.9 2-3.5c-.73-.994-.5-2-.5-3 1-1 3 2.5 3 2.5h2s.78-1.992 2.5-3c1 0 1 3 1 3" fill="#fff"/><circle cx="15" cy="15.5" r=".8" fill="#1b1b1b"/><path d="M14.933 15.75a.5 1.5 30 1 1-.866-.5.5 1.5 30 1 1 .866.5z" fill="#1b1b1b"/></g></svg>`,
    n: `<svg viewBox="0 0 45 45"><g fill="none" fill-rule="evenodd" stroke="#0d0d0f" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10c10.5 1 16.5 8 16 29H15c0-9 10-6.5 8-21" fill="#1e1e22"/><path d="M24 18c.38 2.91-5.55 7.37-8 9-3 2-2.82 4.34-5 4-1.042-.94 1.41-3.04 0-3-1 0 .19 1.23-1 2-1 0-4.003 1-4-4 0-2 6-12 6-12s1.89-1.9 2-3.5c-.73-.994-.5-2-.5-3 1-1 3 2.5 3 2.5h2s.78-1.992 2.5-3c1 0 1 3 1 3" fill="#1e1e22"/><circle cx="15" cy="15.5" r="1" fill="#ececec" stroke="none"/><path d="M34 39c0-10-4-20-11-24" stroke="#ececec" stroke-width="1"/></g></svg>`,
    B: `<svg viewBox="0 0 45 45"><g fill="none" fill-rule="evenodd" stroke="#1b1b1b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><g fill="#fff" stroke-linecap="butt"><path d="M9 36c3.39-.97 10.11.43 13.5-2 3.39 2.43 10.11 1.03 13.5 2 0 0 1.65.54 3 2-.68.97-1.65.99-3 .5-3.39-.97-10.11.46-13.5-1-3.39 1.46-10.11.03-13.5 1-1.354.49-2.323.47-3-.5 1.354-1.94 3-2 3-2z"/><path d="M15 32c2.5 2.5 12.5 2.5 15 0 .5-1.5 0-2 0-2 0-2.5-2.5-4-2.5-4 5.5-1.5 6-11.5-5-15.5-11 4-10.5 14-5 15.5 0 0-2.5 1.5-2.5 4 0 0-.5.5 0 2z"/><circle cx="22.5" cy="8" r="2.5"/></g><path d="M17.5 26h10M15 30h15m-7.5-14.5v5M20 18h5" stroke-linejoin="miter"/></g></svg>`,
    b: `<svg viewBox="0 0 45 45"><g fill="none" fill-rule="evenodd" stroke="#0d0d0f" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><g fill="#1e1e22" stroke-linecap="butt"><path d="M9 36c3.39-.97 10.11.43 13.5-2 3.39 2.43 10.11 1.03 13.5 2 0 0 1.65.54 3 2-.68.97-1.65.99-3 .5-3.39-.97-10.11.46-13.5-1-3.39 1.46-10.11.03-13.5 1-1.354.49-2.323.47-3-.5 1.354-1.94 3-2 3-2z"/><path d="M15 32c2.5 2.5 12.5 2.5 15 0 .5-1.5 0-2 0-2 0-2.5-2.5-4-2.5-4 5.5-1.5 6-11.5-5-15.5-11 4-10.5 14-5 15.5 0 0-2.5 1.5-2.5 4 0 0-.5.5 0 2z"/><circle cx="22.5" cy="8" r="2.5"/></g><path d="M17.5 26h10M15 30h15m-7.5-14.5v5M20 18h5" stroke="#ececec" stroke-linejoin="miter"/></g></svg>`,
    Q: `<svg viewBox="0 0 45 45"><g fill="#fff" fill-rule="evenodd" stroke="#1b1b1b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="12" r="2.2"/><circle cx="14" cy="9" r="2.2"/><circle cx="22.5" cy="8" r="2.2"/><circle cx="31" cy="9" r="2.2"/><circle cx="39" cy="12" r="2.2"/><path d="M9 26c8.5-1.5 21-1.5 27 0l2-12-7 11V11l-5.5 13.5-3-15-3 15-5.5-13.5V25L7 14l2 12z" stroke-linecap="butt"/><path d="M9 26c0 2 1.5 2 2.5 4 1 1.5 1 1 .5 3.5-1.5 1-1.5 2.5-1.5 2.5-1.5 1.5.5 2.5.5 2.5 6.5 1 16.5 1 23 0 0 0 1.5-1 0-2.5 0 0 .5-1.5-1-2.5-.5-2.5-.5-2 .5-3.5 1-2 2.5-2 2.5-4-8.5-1.5-18.5-1.5-27 0z" stroke-linecap="butt"/><path d="M11.5 30c3.5-1 18.5-1 22 0M12 33.5c6-1 15-1 21 0" fill="none"/></g></svg>`,
    q: `<svg viewBox="0 0 45 45"><g fill="#1e1e22" fill-rule="evenodd" stroke="#0d0d0f" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="12" r="2.2"/><circle cx="14" cy="9" r="2.2"/><circle cx="22.5" cy="8" r="2.2"/><circle cx="31" cy="9" r="2.2"/><circle cx="39" cy="12" r="2.2"/><path d="M9 26c8.5-1.5 21-1.5 27 0l2.5-12.5L31 25l-.3-14.1-5.2 13.6-3-14.5-3 14.5-5.2-13.6L14 25 6.5 13.5 9 26z" stroke-linecap="butt"/><path d="M9 26c0 2 1.5 2 2.5 4 1 1.5 1 1 .5 3.5-1.5 1-1.5 2.5-1.5 2.5-1.5 1.5.5 2.5.5 2.5 6.5 1 16.5 1 23 0 0 0 1.5-1 0-2.5 0 0 .5-1.5-1-2.5-.5-2.5-.5-2 .5-3.5 1-2 2.5-2 2.5-4-8.5-1.5-18.5-1.5-27 0z" stroke-linecap="butt"/><path d="M11 38.5a35 35 1 0 0 23 0" fill="none" stroke="#0d0d0f"/><path d="M11.5 30c3.5-1 18.5-1 22 0M12 33.5c6-1 15-1 21 0" fill="none" stroke="#ececec" stroke-width="1"/></g></svg>`,
    K: `<svg viewBox="0 0 45 45"><g fill="none" fill-rule="evenodd" stroke="#1b1b1b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M22.5 11.63V6M20 8h5" stroke-linejoin="miter"/><path d="M22.5 25s4.5-7.5 3-10.5c0 0-1-2.5-3-2.5s-3 2.5-3 2.5c-1.5 3 3 10.5 3 10.5" fill="#fff" stroke-linecap="butt"/><path d="M11.5 37c5.5 3.5 15.5 3.5 21 0v-7s9-4.5 6-10.5c-4-6.5-13.5-3.5-16 4V27v-3.5c-3.5-7.5-13-10.5-16-4-3 6 5 10 5 10V37z" fill="#fff"/><path d="M11.5 30c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0"/></g></svg>`,
    k: `<svg viewBox="0 0 45 45"><g fill="none" fill-rule="evenodd" stroke="#0d0d0f" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M22.5 11.63V6M20 8h5" stroke-linejoin="miter"/><path d="M22.5 25s4.5-7.5 3-10.5c0 0-1-2.5-3-2.5s-3 2.5-3 2.5c-1.5 3 3 10.5 3 10.5" fill="#1e1e22" stroke-linecap="butt"/><path d="M11.5 37c5.5 3.5 15.5 3.5 21 0v-7s9-4.5 6-10.5c-4-6.5-13.5-3.5-16 4V27v-3.5c-3.5-7.5-13-10.5-16-4-3 6 5 10 5 10V37z" fill="#1e1e22"/><path d="M11.5 30c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0" stroke="#ececec" stroke-width="1"/></g></svg>`,
  };

  const START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
  const VALID_THEMES = ["wood", "green", "slate", "midnight"];
  const PIECE_VALUES = { p: 1, n: 3, b: 3, r: 5, q: 9 };

  const state = {
    mode: "play",
    startFen: null,
    moves: [],
    sanMoves: [],
    fenHistory: [START_FEN],
    viewPly: null,
    historyLegalMoves: null,
    historyInCheck: false,
    historyStatus: null,
    fen: START_FEN,
    turn: "w",
    incheck: false,
    legalMoves: [],
    status: "playing",
    humanColor: "w",
    flipped: false,
    selectedSq: null,
    busy: false,
    lastMove: null,
    suggestedMove: null,
    whiteEvalCp: 0,
    whiteEvalMate: null,
    soundEnabled: true,
    audioCtx: null,
    endReasonWinner: null,
    annotatedSquares: new Set(),
    userArrows: [],
    sfBestMove: null,
    hoverCandMove: null,
    rankedArrows: [],
    enginePvArrows: [],
    lastPvLines: [],
    linesRequestId: 0,
    evalHistory: [0],
    lastTelemetryCands: [],
    pendingSlideMoves: [],
    skipNextSlide: false,
    lastMoveMeta: null,
    animateLastMoveFx: false,
    lastSacrificeSq: null,
    lastBrilliantSq: null,
    lastGreatSq: null,
    engineReqGen: 0,
  };

  const freeState = {
    board: Array.from({ length: 8 }, () => Array(8).fill(null)),
    turn: "w",
    selectedTool: null, // null = drag/click-move any piece; "K".."p" or "ERASE" = stamp mode
    setupError: null,
    draggingFromSq: null,
  };

  const clockState = {
    enabled: false,
    baseMs: 0,
    incMs: 0,
    wMs: 0,
    bMs: 0,
    running: false,
    pausedForEngine: false,
    lastTickAt: 0,
    timerId: null,
  };

  const editorState = {
    board: Array.from({ length: 8 }, () => Array(8).fill(null)),
    selectedTool: "P",
  };

  const reviewState = {
    data: null,
    selectedFilter: null,
    chesscomGames: [],
    chesscomUsername: "",
    selectedChesscomGameIdx: null,
    activeTab: "report",
    coachVoiceEnabled: true,
    followUpBoard: null,
    followUpTimer: null,
    followUpGen: 0,
    coachAudio: null,
    coachSpeechGen: 0,
    branch: null,
    legalCache: {},
    branchGen: 0,
  };

  const REVIEW_CLASSES = [
    { key: "brilliant", label: "Brilliant", badge: "!!" },
    { key: "great", label: "Great", badge: "!" },
    { key: "best", label: "Best", badge: "★" },
    { key: "excellent", label: "Excellent", badge: "✓" },
    { key: "good", label: "Good", badge: "·" },
    { key: "book", label: "Book", badge: "📖" },
    { key: "inaccuracy", label: "Inaccuracy", badge: "?!" },
    { key: "mistake", label: "Mistake", badge: "?" },
    { key: "blunder", label: "Blunder", badge: "??" },
  ];
  const REVIEW_CLASS_MAP = Object.fromEntries(REVIEW_CLASSES.map((c) => [c.key, c]));

  const els = {
    modePlayBtn: document.getElementById("modePlayBtn"),
    modeAnalysisBtn: document.getElementById("modeAnalysisBtn"),
    modeFreeBtn: document.getElementById("modeFreeBtn"),
    modeReviewBtn: document.getElementById("modeReviewBtn"),
    reviewPanel: document.getElementById("reviewPanel"),
    reviewStatusBadge: document.getElementById("reviewStatusBadge"),
    reviewBackToGamesBtn: document.getElementById("reviewBackToGamesBtn"),
    reviewToggleImportBtn: document.getElementById("reviewToggleImportBtn"),
    reviewImportBox: document.getElementById("reviewImportBox"),
    chesscomUserInput: document.getElementById("chesscomUserInput"),
    chesscomFetchBtn: document.getElementById("chesscomFetchBtn"),
    chesscomGamesWrap: document.getElementById("chesscomGamesWrap"),
    chesscomGamesTitle: document.getElementById("chesscomGamesTitle"),
    chesscomReturnReviewBtn: document.getElementById("chesscomReturnReviewBtn"),
    chesscomGamesList: document.getElementById("chesscomGamesList"),
    pgnReviewInput: document.getElementById("pgnReviewInput"),
    pgnFileInput: document.getElementById("pgnFileInput"),
    uploadPgnBtn: document.getElementById("uploadPgnBtn"),
    reviewDepthSelect: document.getElementById("reviewDepthSelect"),
    analyzePgnBtn: document.getElementById("analyzePgnBtn"),
    reviewError: document.getElementById("reviewError"),
    reviewReportCard: document.getElementById("reviewReportCard"),
    reviewMatchTitle: document.getElementById("reviewMatchTitle"),
    reviewMatchMeta: document.getElementById("reviewMatchMeta"),
    reviewWhiteLabel: document.getElementById("reviewWhiteLabel"),
    reviewBlackLabel: document.getElementById("reviewBlackLabel"),
    reviewWhiteAcc: document.getElementById("reviewWhiteAcc"),
    reviewBlackAcc: document.getElementById("reviewBlackAcc"),
    reviewWhiteAcpl: document.getElementById("reviewWhiteAcpl"),
    reviewBlackAcpl: document.getElementById("reviewBlackAcpl"),
    reviewWhiteGameElo: document.getElementById("reviewWhiteGameElo"),
    reviewBlackGameElo: document.getElementById("reviewBlackGameElo"),
    reviewPhaseTableBody: document.getElementById("reviewPhaseTableBody"),
    reviewMoveCallout: document.getElementById("reviewMoveCallout"),
    reviewPrevMistakeBtn: document.getElementById("reviewPrevMistakeBtn"),
    reviewNextMistakeBtn: document.getElementById("reviewNextMistakeBtn"),
    reviewPracticeBtn: document.getElementById("reviewPracticeBtn"),
    reviewClassTableBody: document.getElementById("reviewClassTableBody"),
    reviewGraphWrap: document.getElementById("reviewGraphWrap"),
    reviewGraphSvg: document.getElementById("reviewGraphSvg"),
    reviewNavStartBtn: document.getElementById("reviewNavStartBtn"),
    reviewNavPrevBtn: document.getElementById("reviewNavPrevBtn"),
    reviewNavPlyLabel: document.getElementById("reviewNavPlyLabel"),
    reviewNavNextBtn: document.getElementById("reviewNavNextBtn"),
    reviewNavEndBtn: document.getElementById("reviewNavEndBtn"),
    reviewCalloutEmblem: document.getElementById("reviewCalloutEmblem"),
    reviewCalloutText: document.getElementById("reviewCalloutText"),
    reviewMoveList: document.getElementById("reviewMoveList"),
    reviewSubTabs: document.getElementById("reviewSubTabs"),
    reviewTabReportBtn: document.getElementById("reviewTabReportBtn"),
    reviewTabAnalysisBtn: document.getElementById("reviewTabAnalysisBtn"),
    reviewReportTabPane: document.getElementById("reviewReportTabPane"),
    reviewAnalysisTabPane: document.getElementById("reviewAnalysisTabPane"),
    reviewCoachOverview: document.getElementById("reviewCoachOverview"),
    coachSummaryHeadline: document.getElementById("coachSummaryHeadline"),
    coachSummaryBody: document.getElementById("coachSummaryBody"),
    startCoachReviewBtn: document.getElementById("startCoachReviewBtn"),
    coachCard: document.getElementById("coachCard"),
    coachAvatarWrap: document.getElementById("coachAvatarWrap"),
    coachTopicBadge: document.getElementById("coachTopicBadge"),
    coachVoiceToggleBtn: document.getElementById("coachVoiceToggleBtn"),
    coachReplayVoiceBtn: document.getElementById("coachReplayVoiceBtn"),
    coachBubble: document.getElementById("coachBubble"),
    coachHeadline: document.getElementById("coachHeadline"),
    coachBody: document.getElementById("coachBody"),
    coachShowLineBtn: document.getElementById("coachShowLineBtn"),
    coachResetLineBtn: document.getElementById("coachResetLineBtn"),
    coachEvalPill: document.getElementById("coachEvalPill"),
    reviewTimelineCard: document.getElementById("reviewTimelineCard"),
    engineControlsCard: document.getElementById("engineControlsCard"),
    decisionCard: document.getElementById("decisionCard"),
    movesPgnCard: document.getElementById("movesPgnCard"),
    engineLinesSelectors: document.getElementById("engineLinesSelectors"),
    gameActionBar: document.getElementById("gameActionBar"),
    freeBankTop: document.getElementById("freeBankTop"),
    freeBankBottom: document.getElementById("freeBankBottom"),
    freeBoardDock: document.getElementById("freeBoardDock"),
    freeTurnWhite: document.getElementById("freeTurnWhite"),
    freeTurnBlack: document.getElementById("freeTurnBlack"),
    freeCalculateBtn: document.getElementById("freeCalculateBtn"),
    arrowCountSelect: document.getElementById("arrowCountSelect"),
    freeModeMoveBtn: document.getElementById("freeModeMoveBtn"),
    freeModeEraseBtn: document.getElementById("freeModeEraseBtn"),
    freeStartBtn: document.getElementById("freeStartBtn"),
    freeClearBtn: document.getElementById("freeClearBtn"),
    freeTrashZone: document.getElementById("freeTrashZone"),
    freeSetupHint: document.getElementById("freeSetupHint"),
    freeSetupHintText: document.getElementById("freeSetupHintText"),
    freeHintSwitchBtn: document.getElementById("freeHintSwitchBtn"),
    engineLinesCard: document.getElementById("engineLinesCard"),
    engineLinesDepthBadge: document.getElementById("engineLinesDepthBadge"),
    engineLinesBody: document.getElementById("engineLinesBody"),
    arrowSourceSelect: document.getElementById("arrowSourceSelect"),
    evalPctBadge: document.getElementById("evalPctBadge"),
    openingBadge: document.getElementById("openingBadge"),
    evalGraphWrap: document.getElementById("evalGraphWrap"),
    evalGraphSvg: document.getElementById("evalGraphSvg"),
    themeSelect: document.getElementById("themeSelect"),
    soundBtn: document.getElementById("soundBtn"),
    board: document.getElementById("board"),
    arrowOverlay: document.getElementById("arrowOverlay"),
    statusBadge: document.getElementById("statusBadge"),
    thinkingOverlay: document.getElementById("thinkingOverlay"),
    topPlayerBar: document.getElementById("topPlayerBar"),
    bottomPlayerBar: document.getElementById("bottomPlayerBar"),
    topAvatar: document.getElementById("topAvatar"),
    bottomAvatar: document.getElementById("bottomAvatar"),
    topPlayerName: document.getElementById("topPlayerName"),
    bottomPlayerName: document.getElementById("bottomPlayerName"),
    topCaptured: document.getElementById("topCaptured"),
    bottomCaptured: document.getElementById("bottomCaptured"),
    topMatAdv: document.getElementById("topMatAdv"),
    bottomMatAdv: document.getElementById("bottomMatAdv"),
    topClock: document.getElementById("topClock"),
    bottomClock: document.getElementById("bottomClock"),
    evalBadge: document.getElementById("evalBadge"),
    evalBarWhite: document.getElementById("evalBarWhite"),
    evalBarLabel: document.getElementById("evalBarLabel"),
    turnIndicator: document.getElementById("turnIndicator"),
    resignBtn: document.getElementById("resignBtn"),
    personalitySelect: document.getElementById("personalitySelect"),
    eloSlider: document.getElementById("eloSlider"),
    eloLabel: document.getElementById("eloLabel"),
    clockSelect: document.getElementById("clockSelect"),
    movetimeSelect: document.getElementById("movetimeSelect"),
    humanStyleToggle: document.getElementById("humanStyleToggle"),
    limitStrengthToggle: document.getElementById("limitStrengthToggle"),
    bookToggle: document.getElementById("bookToggle"),
    autoAskLabel: document.getElementById("autoAskLabel"),
    autoAskToggle: document.getElementById("autoAskToggle"),
    playSuggestedBtn: document.getElementById("playSuggestedBtn"),
    decisionModeBadge: document.getElementById("decisionModeBadge"),
    decisionSummary: document.getElementById("decisionSummary"),
    candidateBody: document.getElementById("candidateBody"),
    copyPgnBtn: document.getElementById("copyPgnBtn"),
    downloadPgnBtn: document.getElementById("downloadPgnBtn"),
    navStartBtn: document.getElementById("navStartBtn"),
    navPrevBtn: document.getElementById("navPrevBtn"),
    navPlyLabel: document.getElementById("navPlyLabel"),
    navNextBtn: document.getElementById("navNextBtn"),
    navEndBtn: document.getElementById("navEndBtn"),
    moveList: document.getElementById("moveList"),
    fenInput: document.getElementById("fenInput"),
    fenError: document.getElementById("fenError"),
    promotionModal: document.getElementById("promotionModal"),
    promoChoices: document.getElementById("promoChoices"),
    editorModal: document.getElementById("editorModal"),
    editorPalette: document.getElementById("editorPalette"),
    editorBoard: document.getElementById("editorBoard"),
    editorTurnSelect: document.getElementById("editorTurnSelect"),
    castleWK: document.getElementById("castleWK"),
    castleWQ: document.getElementById("castleWQ"),
    castleBK: document.getElementById("castleBK"),
    castleBQ: document.getElementById("castleBQ"),
    editorError: document.getElementById("editorError"),
  };

  async function postJson(url, payload) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Request failed");
    return data;
  }

  function stopClockInterval() {
    if (clockState.timerId !== null) {
      clearInterval(clockState.timerId);
      clockState.timerId = null;
    }
    clockState.running = false;
  }

  function formatClockMs(ms) {
    const clamped = Math.max(0, ms);
    const totalTenths = Math.floor(clamped / 100);
    const totalSecs = Math.floor(totalTenths / 10);
    const mins = Math.floor(totalSecs / 60);
    const secs = totalSecs % 60;
    if (clamped < 10000) {
      const tenths = totalTenths % 10;
      return `${mins}:${String(secs).padStart(2, "0")}.${tenths}`;
    }
    return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  }

  function updateClockUI() {
    const show = clockState.enabled && state.mode === "play";
    els.topClock.classList.toggle("hidden", !show);
    els.bottomClock.classList.toggle("hidden", !show);
    if (!show) return;

    const topIsBlack = !state.flipped;
    const topMs = topIsBlack ? clockState.bMs : clockState.wMs;
    const bottomMs = topIsBlack ? clockState.wMs : clockState.bMs;
    const topColor = topIsBlack ? "b" : "w";
    const bottomColor = topIsBlack ? "w" : "b";

    els.topClock.textContent = formatClockMs(topMs);
    els.bottomClock.textContent = formatClockMs(bottomMs);

    const activePlay = clockState.running && state.status === "playing";
    els.topClock.classList.toggle("active", activePlay && state.turn === topColor);
    els.bottomClock.classList.toggle("active", activePlay && state.turn === bottomColor);
    els.topClock.classList.toggle("low", topMs <= 15000);
    els.bottomClock.classList.toggle("low", bottomMs <= 15000);
  }

  function resetClocks() {
    stopClockInterval();
    const val = els.clockSelect.value;
    if (val === "none" || state.mode !== "play") {
      clockState.enabled = false;
      clockState.baseMs = 0;
      clockState.incMs = 0;
      clockState.wMs = 0;
      clockState.bMs = 0;
      updateClockUI();
      return;
    }
    const [baseSec, incSec] = val.split("+").map((n) => parseInt(n, 10) || 0);
    clockState.enabled = true;
    clockState.baseMs = baseSec * 1000;
    clockState.incMs = incSec * 1000;
    clockState.wMs = clockState.baseMs;
    clockState.bMs = clockState.baseMs;
    clockState.lastTickAt = performance.now();
    updateClockUI();
  }

  function ensureClockRunning() {
    if (!clockState.enabled || state.mode !== "play" || state.status !== "playing") {
      stopClockInterval();
      updateClockUI();
      return;
    }
    if (state.moves.length === 0 && state.turn === state.humanColor) {
      updateClockUI();
      return;
    }
    clockState.lastTickAt = performance.now();
    if (!clockState.running) {
      clockState.running = true;
      clockState.timerId = setInterval(() => {
        if (!clockState.running || state.status !== "playing") return;
        const now = performance.now();
        const dt = Math.max(0, now - clockState.lastTickAt);
        clockState.lastTickAt = now;
        if (clockState.pausedForEngine) {
          // Visual countdown only; authoritative elapsedMs reconciles on response
          if (state.turn === "w") clockState.wMs = Math.max(0, clockState.wMs - dt);
          else clockState.bMs = Math.max(0, clockState.bMs - dt);
          updateClockUI();
          return;
        }
        if (state.turn === "w") {
          clockState.wMs = Math.max(0, clockState.wMs - dt);
          if (clockState.wMs <= 0) handleTimeout("w");
        } else {
          clockState.bMs = Math.max(0, clockState.bMs - dt);
          if (clockState.bMs <= 0) handleTimeout("b");
        }
        updateClockUI();
      }, 100);
    }
    updateClockUI();
  }

  function handleTimeout(flaggedSide) {
    stopClockInterval();
    state.status = "timeout";
    state.endReasonWinner = flaggedSide === "w" ? "Black" : "White";
    state.selectedSq = null;
    playMoveSound(null, "timeout");
    updateStatus();
    renderBoard();
    updateClockUI();
  }

  function applyTheme(themeName) {
    const theme = VALID_THEMES.includes(themeName) ? themeName : "wood";
    for (const t of VALID_THEMES) {
      els.board.classList.remove(`theme-${t}`);
      els.editorBoard.classList.remove(`theme-${t}`);
    }
    els.board.classList.add(`theme-${theme}`);
    els.editorBoard.classList.add(`theme-${theme}`);
    if (els.themeSelect.value !== theme) els.themeSelect.value = theme;
    try {
      localStorage.setItem("humanfish_theme", theme);
    } catch (_) {}
  }

  function updateEvalVisuals(whiteCp, whiteMate) {
    state.whiteEvalCp = whiteCp !== undefined && whiteCp !== null ? whiteCp : 0;
    state.whiteEvalMate = whiteMate !== undefined ? whiteMate : null;

    if (whiteMate !== null && whiteMate !== undefined) {
      const sign = whiteMate > 0 ? "+" : "-";
      els.evalBadge.textContent = `${sign}M${Math.abs(whiteMate)}`;
      const pct = whiteMate > 0 ? 100 : 0;
      els.evalBarWhite.style.height = `${pct}%`;
      els.evalBarLabel.textContent = `M${Math.abs(whiteMate)}`;
      els.evalBarLabel.classList.toggle("top-dark", whiteMate < 0);
      updateEvalMatePct(whiteMate);
      return;
    }

    const pawns = (whiteCp || 0) / 100;
    els.evalBadge.textContent = `${pawns >= 0 ? "+" : ""}${pawns.toFixed(2)}`;
    // Logistic curve for smooth visual win-chance bar clamped to [4%, 96%]
    const clampedCp = Math.max(-1000, Math.min(1000, whiteCp || 0));
    const winPct = 50 + 50 * (2 / (1 + Math.exp(-0.004 * clampedCp)) - 1);
    const barPct = Math.max(4, Math.min(96, winPct));
    els.evalBarWhite.style.height = `${barPct.toFixed(1)}%`;
    els.evalBarLabel.textContent = Math.abs(pawns).toFixed(1);
    els.evalBarLabel.classList.toggle("top-dark", (whiteCp || 0) < 0);
    if (els.evalPctBadge) {
      els.evalPctBadge.textContent = `${Math.round(winPct)}% W`;
    }
  }

  function updateEvalMatePct(whiteMate) {
    if (els.evalPctBadge) {
      els.evalPctBadge.textContent = whiteMate > 0 ? "100% W" : "0% W";
    }
  }

  const OPENINGS = [
    ["e4 e5 Nf3 Nc6 Bb5 a6", "Ruy Lopez · Morphy Defense"],
    ["e4 e5 Nf3 Nc6 Bb5 Nf6", "Ruy Lopez · Berlin Defense"],
    ["e4 e5 Nf3 Nc6 Bb5", "Ruy Lopez (Spanish)"],
    ["e4 e5 Nf3 Nc6 Bc4 Bc5 b4", "Italian · Evans Gambit"],
    ["e4 e5 Nf3 Nc6 Bc4 Bc5", "Italian · Giuoco Piano"],
    ["e4 e5 Nf3 Nc6 Bc4 Nf6", "Italian · Two Knights"],
    ["e4 e5 Nf3 Nc6 Bc4", "Italian Game"],
    ["e4 e5 Nf3 Nc6 d4", "Scotch Game"],
    ["e4 e5 f4 exf4", "King's Gambit Accepted"],
    ["e4 e5 f4", "King's Gambit"],
    ["e4 e5 Nc3", "Vienna Game"],
    ["e4 e5 Nf3 Nf6", "Petrov's Defense"],
    ["e4 e5 Nf3 d6", "Philidor Defense"],
    ["e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 a6", "Sicilian · Najdorf"],
    ["e4 c5 Nf3 d6 d4 cxd4 Nxd4 Nf6 Nc3 g6", "Sicilian · Dragon"],
    ["e4 c5 Nf3 Nc6 d4", "Sicilian · Open"],
    ["e4 c5 c3", "Sicilian · Alapin"],
    ["e4 c5", "Sicilian Defense"],
    ["e4 e6 d4 d5", "French Defense"],
    ["e4 c6 d4 d5", "Caro-Kann Defense"],
    ["e4 d5", "Scandinavian Defense"],
    ["e4 d6 d4 Nf6 Nc3", "Pirc Defense"],
    ["d4 d5 c4 c6", "Slav Defense"],
    ["d4 d5 c4 e6", "Queen's Gambit Declined"],
    ["d4 d5 c4 dxc4", "Queen's Gambit Accepted"],
    ["d4 d5 c4", "Queen's Gambit"],
    ["d4 d5 Bf4", "London System"],
    ["d4 Nf6 c4 g6 Nc3 Bg7", "King's Indian Defense"],
    ["d4 Nf6 c4 e6 Nc3 Bb4", "Nimzo-Indian Defense"],
    ["d4 Nf6 c4", "Indian Defense"],
    ["c4 e5", "English Opening · Reversed Sicilian"],
    ["c4", "English Opening"],
    ["Nf3", "Reti Opening"],
    ["e4", "King's Pawn Opening"],
    ["d4", "Queen's Pawn Opening"],
  ];

  function detectOpeningName() {
    if (state.startFen && state.startFen !== START_FEN) {
      return state.mode === "free" ? "Custom Free Board" : "Custom Position";
    }
    if (!state.sanMoves || state.sanMoves.length === 0) return "Starting Position";
    const line = state.sanMoves.map((s) => s.replace(/[+#]$/, "")).join(" ");
    for (const [prefix, name] of OPENINGS) {
      if (line === prefix || line.startsWith(prefix + " ")) return name;
    }
    return "Custom Opening";
  }

  function renderEvalGraphTo(svgEl) {
    if (!svgEl) return;
    const W = 320;
    const H = 56;
    const midY = H / 2;
    const maxPly = Math.max(1, state.moves.length);
    const activePly = getCurrentPly();
    const pts = [];
    let lastKnownCp = 0;
    for (let i = 0; i <= state.moves.length; i++) {
      const cp = state.evalHistory[i] !== undefined ? state.evalHistory[i] : lastKnownCp;
      lastKnownCp = cp;
      const clamped = Math.max(-600, Math.min(600, cp));
      const x = (i / maxPly) * W;
      const y = midY - (clamped / 600) * (midY - 4);
      pts.push({ x, y, cp: clamped });
    }
    if (pts.length === 1) {
      pts.push({ x: W, y: pts[0].y, cp: pts[0].cp });
    }

    const lineD = pts.map((p, idx) => `${idx === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    const areaD = `M0,${midY} ` + pts.map((p) => `L${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ") + ` L${pts[pts.length - 1].x.toFixed(1)},${midY} Z`;
    const activeX = ((activePly / maxPly) * W).toFixed(1);
    const curCp = pts[activePly] ? pts[activePly].cp : lastKnownCp;
    const curY = (midY - (Math.max(-600, Math.min(600, curCp)) / 600) * (midY - 4)).toFixed(1);

    let extraDots = "";
    if (state.mode === "review" && reviewState.data && Array.isArray(reviewState.data.moves)) {
      for (const mv of reviewState.data.moves) {
        const pt = pts[mv.ply];
        if (!pt) continue;
        let dotColor = null;
        if (mv.classification === "blunder") dotColor = "#ef4444";
        else if (mv.classification === "mistake") dotColor = "#f97316";
        else if (mv.classification === "brilliant") dotColor = "#06b6d4";
        if (dotColor) {
          extraDots += `<circle cx="${pt.x.toFixed(1)}" cy="${pt.y.toFixed(1)}" r="2.6" fill="${dotColor}" stroke="#0f172a" stroke-width="0.6" />`;
        }
      }
    }

    svgEl.innerHTML = `
      <line x1="0" y1="${midY}" x2="${W}" y2="${midY}" stroke="#2f3746" stroke-width="1" stroke-dasharray="3 3" />
      <path d="${areaD}" fill="rgba(226, 232, 240, 0.24)" />
      <path d="${lineD}" fill="none" stroke="#93c5fd" stroke-width="1.8" stroke-linejoin="round" />
      ${extraDots}
      <line x1="${activeX}" y1="0" x2="${activeX}" y2="${H}" stroke="rgba(249, 115, 22, 0.55)" stroke-width="1.2" />
      <circle cx="${activeX}" cy="${curY}" r="3.4" fill="#f97316" stroke="#fff" stroke-width="1" />
    `;
  }

  function renderEvalGraph() {
    renderEvalGraphTo(els.evalGraphSvg);
    if (state.mode === "review") {
      renderEvalGraphTo(els.reviewGraphSvg);
    }
  }

  function updateSoundButton() {
    els.soundBtn.textContent = state.soundEnabled ? "🔊 Sound" : "🔇 Muted";
    els.soundBtn.classList.toggle("muted", !state.soundEnabled);
  }

  function ensureAudioCtx() {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return null;
    if (!state.audioCtx) state.audioCtx = new AudioCtx();
    if (state.audioCtx.state === "suspended") {
      state.audioCtx.resume().catch(() => {});
    }
    return state.audioCtx;
  }

  function playNoiseBurst(ctx, delay, durationSec, filterFreq, q, gainPeak) {
    try {
      const sampleRate = ctx.sampleRate || 44100;
      const length = Math.max(64, Math.floor(sampleRate * durationSec));
      const buffer = ctx.createBuffer(1, length, sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < length; i++) {
        // Exponentially decaying white noise transient for crisp wood knock
        const env = Math.pow(1 - i / length, 2.6);
        data[i] = (Math.random() * 2 - 1) * env;
      }
      const src = ctx.createBufferSource();
      src.buffer = buffer;
      const filter = ctx.createBiquadFilter();
      filter.type = "bandpass";
      filter.frequency.setValueAtTime(filterFreq, ctx.currentTime + delay);
      filter.Q.setValueAtTime(q, ctx.currentTime + delay);
      const gain = ctx.createGain();
      const t0 = ctx.currentTime + delay;
      gain.gain.setValueAtTime(gainPeak, t0);
      gain.gain.exponentialRampToValueAtTime(0.001, t0 + durationSec);
      src.connect(filter);
      filter.connect(gain);
      gain.connect(ctx.destination);
      src.start(t0);
      src.stop(t0 + durationSec + 0.01);
    } catch (_) {}
  }

  function playTone(freq, endFreq, durationSec, type = "triangle", gainPeak = 0.14, delay = 0) {
    if (!state.soundEnabled) return;
    try {
      const ctx = ensureAudioCtx();
      if (!ctx) return;
      const now = ctx.currentTime + delay;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, now);
      if (endFreq !== freq) {
        osc.frequency.exponentialRampToValueAtTime(endFreq, now + durationSec);
      }
      gain.gain.setValueAtTime(0.001, now);
      gain.gain.linearRampToValueAtTime(gainPeak, now + 0.004);
      gain.gain.exponentialRampToValueAtTime(0.001, now + durationSec);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + durationSec + 0.02);
    } catch (_) {}
  }

  function playWoodMove(delay = 0, pitch = 1.0) {
    const ctx = ensureAudioCtx();
    if (!ctx) return;
    playNoiseBurst(ctx, delay, 0.032, 850 * pitch, 2.2, 0.19);
    playTone(195 * pitch, 82 * pitch, 0.058, "triangle", 0.17, delay);
  }

  function playChessComCapture() {
    // Crisp Chess.com-style double-transient woody snap & thwack
    const ctx = ensureAudioCtx();
    if (!ctx) return;
    // 1) Initial sharp piece-on-piece clack
    playNoiseBurst(ctx, 0, 0.026, 1750, 2.4, 0.34);
    playTone(540, 165, 0.042, "triangle", 0.22, 0);
    // 2) Settling heavy wooden board knock
    playNoiseBurst(ctx, 0.016, 0.045, 980, 1.9, 0.28);
    playTone(255, 88, 0.072, "sine", 0.25, 0.014);
  }

  function playCheckmateSound() {
    if (!state.soundEnabled) return;
    const ctx = ensureAudioCtx();
    if (!ctx) return;
    // Heavy strike + king fall wooden thump + dramatic checkmate chord
    playChessComCapture();
    playNoiseBurst(ctx, 0.14, 0.08, 420, 1.8, 0.28);
    playTone(165, 58, 0.18, "triangle", 0.24, 0.13);
    playTone(587.33, 587.33, 0.14, "sine", 0.13, 0.06);
    playTone(739.99, 739.99, 0.16, "sine", 0.14, 0.14);
    playTone(880.0, 880.0, 0.34, "triangle", 0.16, 0.22);
  }

  function playMoveSound(meta, status) {
    if (!state.soundEnabled) return;
    if (status === "checkmate") {
      playCheckmateSound();
      return;
    }
    if (status && status !== "playing") {
      playWoodMove(0, 1.0);
      playTone(440, 554.37, 0.14, "sine", 0.13, 0.05);
      playTone(554.37, 659.25, 0.22, "sine", 0.14, 0.16);
      return;
    }
    if (!meta) return;
    if (meta.isCheck) {
      if (meta.isCapture) playChessComCapture();
      else playWoodMove(0, 1.05);
      playTone(880, 620, 0.12, "sine", 0.13, 0.01);
      playTone(1174, 880, 0.14, "sine", 0.08, 0.02);
    } else if (meta.isPromotion) {
      playWoodMove(0, 1.15);
      playTone(523.25, 783.99, 0.16, "triangle", 0.14, 0.03);
    } else if (meta.isCastle) {
      playWoodMove(0, 1.0);
      playWoodMove(0.085, 1.12);
    } else if (meta.isCapture) {
      playChessComCapture();
    } else {
      playWoodMove(0, 1.0);
    }
  }

  function playBrilliantChime() {
    if (!state.soundEnabled) return;
    playTone(523.25, 523.25, 0.14, "sine", 0.12, 0.0);
    playTone(659.25, 659.25, 0.16, "sine", 0.13, 0.06);
    playTone(783.99, 783.99, 0.18, "sine", 0.14, 0.12);
    playTone(1046.5, 1046.5, 0.28, "triangle", 0.15, 0.18);
  }

  function playGreatChime() {
    if (!state.soundEnabled) return;
    playTone(587.33, 587.33, 0.12, "sine", 0.11, 0.0);
    playTone(880.0, 880.0, 0.22, "triangle", 0.13, 0.06);
  }

  function queueSlideForUci(uci, reverse = false) {
    if (state.skipNextSlide) {
      state.skipNextSlide = false;
      state.pendingSlideMoves = [];
      return;
    }
    if (!uci || uci.length < 4) return;
    const from = uci.slice(0, 2);
    const to = uci.slice(2, 4);
    const list = [reverse ? { from: to, to: from } : { from, to }];
    // Include castling rook slide alongside king
    const castleRooks = {
      e1g1: ["h1", "f1"],
      e1c1: ["a1", "d1"],
      e8g8: ["h8", "f8"],
      e8c8: ["a8", "d8"],
    };
    const rookPair = castleRooks[uci.slice(0, 4)];
    if (rookPair) {
      list.push(reverse ? { from: rookPair[1], to: rookPair[0] } : { from: rookPair[0], to: rookPair[1] });
    }
    state.pendingSlideMoves = list;
  }

  function parseBoard(fen) {
    const board = Array.from({ length: 8 }, () => Array(8).fill(null));
    const rows = fen.split(" ")[0].split("/");
    for (let r = 0; r < 8; r++) {
      let c = 0;
      for (const ch of rows[r]) {
        if (/\d/.test(ch)) {
          c += parseInt(ch, 10);
        } else {
          board[7 - r][c] = ch;
          c++;
        }
      }
    }
    return board;
  }

  function buildFenFromBoard(board, turn, castling) {
    const rows = [];
    for (let r = 7; r >= 0; r--) {
      let empty = 0;
      let rowStr = "";
      for (let c = 0; c < 8; c++) {
        const p = board[r][c];
        if (!p) {
          empty++;
        } else {
          if (empty > 0) {
            rowStr += String(empty);
            empty = 0;
          }
          rowStr += p;
        }
      }
      if (empty > 0) rowStr += String(empty);
      rows.push(rowStr);
    }
    return `${rows.join("/")} ${turn} ${castling || "-"} - 0 1`;
  }

  function coordsToSquare(file, rank) {
    return FILES[file] + String(rank + 1);
  }

  function squareToCenter(sq) {
    const file = FILES.indexOf(sq[0]);
    const rank = parseInt(sq[1], 10) - 1;
    const fIdx = state.flipped ? 7 - file : file;
    const rIdx = state.flipped ? rank : 7 - rank;
    return { x: fIdx * 100 + 50, y: rIdx * 100 + 50 };
  }

  const RANK_ARROW_STYLES = {
    1: { stroke: "rgba(249, 115, 22, 0.94)", fill: "#f97316", marker: "rank1ArrowHead", width: 15 },
    2: { stroke: "rgba(56, 189, 248, 0.88)", fill: "#0284c7", marker: "rank2ArrowHead", width: 12 },
    3: { stroke: "rgba(34, 197, 94, 0.85)", fill: "#16a34a", marker: "rank3ArrowHead", width: 10 },
    4: { stroke: "rgba(168, 85, 247, 0.80)", fill: "#9333ea", marker: "rank4ArrowHead", width: 8.5 },
    5: { stroke: "rgba(236, 72, 153, 0.76)", fill: "#db2777", marker: "rank5ArrowHead", width: 7.5 },
  };

  function drawSvgArrow(uci, stroke, markerId, width = 12, dashed = false, badgeRank = null, badgeFill = null) {
    if (!uci || uci.length < 4) return;
    const from = squareToCenter(uci.slice(0, 2));
    const to = squareToCenter(uci.slice(2, 4));
    const dx = to.x - from.x;
    const dy = to.y - from.y;
    const len = Math.hypot(dx, dy) || 1;
    const trimEnd = 22;
    const endX = to.x - (dx / len) * trimEnd;
    const endY = to.y - (dy / len) * trimEnd;

    const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
    line.setAttribute("x1", String(from.x));
    line.setAttribute("y1", String(from.y));
    line.setAttribute("x2", String(endX));
    line.setAttribute("y2", String(endY));
    line.setAttribute("stroke", stroke);
    line.setAttribute("stroke-width", String(width));
    line.setAttribute("stroke-linecap", "round");
    if (dashed) line.setAttribute("stroke-dasharray", "18 14");
    line.setAttribute("marker-end", `url(#${markerId})`);
    els.arrowOverlay.appendChild(line);

    if (badgeRank !== null) {
      const bx = from.x + dx * 0.62;
      const by = from.y + dy * 0.62;
      const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      circle.setAttribute("cx", bx.toFixed(1));
      circle.setAttribute("cy", by.toFixed(1));
      circle.setAttribute("r", "13");
      circle.setAttribute("fill", badgeFill || "#111827");
      circle.setAttribute("stroke", "#ffffff");
      circle.setAttribute("stroke-width", "2.2");
      els.arrowOverlay.appendChild(circle);

      const label = document.createElementNS("http://www.w3.org/2000/svg", "text");
      label.setAttribute("x", bx.toFixed(1));
      label.setAttribute("y", (by + 4.5).toFixed(1));
      label.setAttribute("text-anchor", "middle");
      label.setAttribute("fill", "#ffffff");
      label.setAttribute("font-size", "14");
      label.setAttribute("font-weight", "800");
      label.setAttribute("font-family", "Inter, sans-serif");
      label.textContent = String(badgeRank);
      els.arrowOverlay.appendChild(label);
    }
  }

  function renderArrow() {
    const defs = els.arrowOverlay.querySelector("defs");
    els.arrowOverlay.innerHTML = "";
    if (defs) els.arrowOverlay.appendChild(defs);

    const viewingHist = isViewingHistory();
    if (state.mode === "review" && reviewState.data) {
      if (reviewState.branch && reviewState.branch.cursor > 0) {
        if (state.enginePvArrows && state.enginePvArrows[0] && state.enginePvArrows[0].move) {
          drawSvgArrow(state.enginePvArrows[0].move, "rgba(34, 197, 94, 0.92)", "reviewBestHead", 13, false);
        }
      } else {
        const ply = getCurrentPly();
        const mv = ply > 0 ? reviewState.data.moves[ply - 1] : null;
        const skipArrowClasses = new Set(["book", "brilliant", "great", "best"]);
        if (mv && mv.bestMove && mv.bestMove !== mv.uci && !skipArrowClasses.has(mv.classification)) {
          drawSvgArrow(mv.bestMove, "rgba(34, 197, 94, 0.92)", "reviewBestHead", 13, false);
        }
      }
      if (state.hoverCandMove) {
        drawSvgArrow(state.hoverCandMove, "rgba(250, 204, 21, 0.88)", "hoverArrowHead", 12, false);
      }
    } else if (!viewingHist) {
      if (state.mode === "play") {
        // In Play vs Engine, ONLY show arrows if user explicitly pressed Ask Player
        if (state.suggestedMove) {
          if (state.sfBestMove && state.sfBestMove !== state.suggestedMove) {
            drawSvgArrow(state.sfBestMove, "rgba(56, 189, 248, 0.78)", "sfArrowHead", 11, true);
          }
          drawSvgArrow(state.suggestedMove, "rgba(249, 115, 22, 0.92)", "suggestArrowHead", 14, false);
        }
      } else {
        const usePersonality = els.arrowSourceSelect && els.arrowSourceSelect.value === "personality";
        const arrows = usePersonality
          ? (state.rankedArrows.length > 0
            ? state.rankedArrows
            : state.suggestedMove
              ? [{ rank: 1, move: state.suggestedMove }]
              : [])
          : (state.enginePvArrows.length > 0
            ? state.enginePvArrows
            : state.rankedArrows.length > 0
              ? state.rankedArrows
              : state.suggestedMove
                ? [{ rank: 1, move: state.suggestedMove }]
                : []);
        const limit = parseInt((els.arrowCountSelect && els.arrowCountSelect.value) || "3", 10) || 3;
        const visible = arrows.slice(0, limit);
        for (let i = visible.length - 1; i >= 0; i--) {
          const item = visible[i];
          const st = RANK_ARROW_STYLES[item.rank] || RANK_ARROW_STYLES[5];
          const showBadge = visible.length > 1 ? item.rank : null;
          drawSvgArrow(item.move, st.stroke, st.marker, st.width, false, showBadge, st.fill);
        }
      }
      if (state.mode !== "play" && state.hoverCandMove && state.hoverCandMove !== state.suggestedMove) {
        drawSvgArrow(state.hoverCandMove, "rgba(250, 204, 21, 0.88)", "hoverArrowHead", 12, false);
      }
    }

    const userColors = {
      green: ["rgba(34, 197, 94, 0.82)", "userGreenHead"],
      red: ["rgba(239, 68, 68, 0.82)", "userRedHead"],
      amber: ["rgba(245, 158, 11, 0.82)", "userAmberHead"],
    };
    for (const arr of state.userArrows) {
      const cfg = userColors[arr.color] || userColors.green;
      drawSvgArrow(arr.from + arr.to, cfg[0], cfg[1], 12, false);
    }
  }

  function computeMaterialAndCaptured(fen) {
    const initial = { P: 8, N: 2, B: 2, R: 2, Q: 1, p: 8, n: 2, b: 2, r: 2, q: 1 };
    const current = { P: 0, N: 0, B: 0, R: 0, Q: 0, p: 0, n: 0, b: 0, r: 0, q: 0 };
    for (const ch of fen.split(" ")[0]) {
      if (ch in current) current[ch]++;
    }
    const glyphs = { Q: "♕", R: "♖", B: "♗", N: "♘", P: "♙", q: "♛", r: "♜", b: "♝", n: "♞", p: "♟" };
    const missingWhite = [];
    const missingBlack = [];
    let whiteMat = 0;
    let blackMat = 0;
    for (const pt of ["Q", "R", "B", "N", "P"]) {
      whiteMat += current[pt] * PIECE_VALUES[pt.toLowerCase()];
      for (let i = current[pt]; i < initial[pt]; i++) missingWhite.push(glyphs[pt]);
    }
    for (const pt of ["q", "r", "b", "n", "p"]) {
      blackMat += current[pt] * PIECE_VALUES[pt];
      for (let i = current[pt]; i < initial[pt]; i++) missingBlack.push(glyphs[pt]);
    }
    return {
      missingWhite: missingWhite.join(""),
      missingBlack: missingBlack.join(""),
      diffWhite: whiteMat - blackMat,
    };
  }

  function getCurrentPly() {
    return state.viewPly === null ? state.moves.length : Math.min(state.viewPly, state.moves.length);
  }

  function isViewingHistory() {
    return state.viewPly !== null && state.viewPly < state.moves.length;
  }

  function getDisplayedFen() {
    if (state.mode === "review" && reviewState.branch && reviewState.branch.cursor > 0) {
      const br = reviewState.branch;
      return br.fenHistory[br.cursor] || state.fenHistory[br.branchPly] || state.fen;
    }
    if (state.mode === "review" && reviewState.followUpBoard && reviewState.followUpBoard.fen) {
      return reviewState.followUpBoard.fen;
    }
    const ply = getCurrentPly();
    return state.fenHistory[ply] || state.fen;
  }

  function getDisplayedTurn() {
    return getDisplayedFen().split(" ")[1] || state.turn;
  }

  function getActiveLegalMoves() {
    if (state.mode === "review") {
      if (reviewState.branch) return reviewState.branch.legalMoves || [];
      return state.historyLegalMoves || [];
    }
    if (isViewingHistory()) {
      return state.mode === "analysis" ? (state.historyLegalMoves || []) : [];
    }
    return state.legalMoves;
  }

  function getGameResultTag() {
    if (state.status === "checkmate") return state.turn === "w" ? "0-1" : "1-0";
    if (state.status === "timeout" || state.status === "resigned") {
      return state.endReasonWinner === "White" ? "1-0" : "0-1";
    }
    if (state.status === "stalemate" || state.status === "draw") return "1/2-1/2";
    return "*";
  }

  function buildPgn() {
    const today = new Date().toISOString().slice(0, 10).replace(/-/g, ".");
    const pers = els.personalitySelect.value;
    const elo = els.limitStrengthToggle.checked ? els.eloSlider.value : "Full";
    const engineTag = els.humanStyleToggle.checked ? `HumanFish (${pers} ${elo})` : "HumanFish (Stockfish)";
    const whiteName = state.mode === "analysis" ? "Analysis White" : state.humanColor === "w" ? "You" : engineTag;
    const blackName = state.mode === "analysis" ? "Analysis Black" : state.humanColor === "b" ? "You" : engineTag;
    const result = getGameResultTag();

    const headers = [
      `[Event "HumanFish Casual Game"]`,
      `[Site "HumanFish Local GUI"]`,
      `[Date "${today}"]`,
      `[White "${whiteName}"]`,
      `[Black "${blackName}"]`,
      `[Result "${result}"]`,
    ];
    if (state.startFen && state.startFen !== START_FEN) {
      headers.push(`[SetUp "1"]`, `[FEN "${state.startFen}"]`);
    }

    const movesToPrint = state.sanMoves.length === state.moves.length ? state.sanMoves : state.moves;
    const tokens = [];
    const startMoveNum = state.startFen ? parseInt(state.startFen.split(" ")[5] || "1", 10) || 1 : 1;
    const startsBlack = state.startFen ? state.startFen.split(" ")[1] === "b" : false;

    for (let i = 0; i < movesToPrint.length; i++) {
      const globalHalf = (startsBlack ? 1 : 0) + i;
      const moveNum = startMoveNum + Math.floor(globalHalf / 2);
      if (i === 0 && startsBlack) {
        tokens.push(`${moveNum}... ${movesToPrint[i]}`);
      } else if (globalHalf % 2 === 0) {
        tokens.push(`${moveNum}. ${movesToPrint[i]}`);
      } else {
        tokens.push(movesToPrint[i]);
      }
    }
    tokens.push(result);
    return `${headers.join("\n")}\n\n${tokens.join(" ")}\n`;
  }

  async function ensureReviewLegalMoves(ply) {
    if (state.mode !== "review" || !reviewState.data) return;
    if (Array.isArray(reviewState.legalCache[ply])) {
      if (!reviewState.branch && getCurrentPly() === ply) {
        state.historyLegalMoves = reviewState.legalCache[ply];
        syncBoardInteractivity();
      }
      return;
    }
    try {
      const st = await postJson("/api/state", {
        fen: state.startFen,
        moves: state.moves.slice(0, ply),
      });
      const legal = st.legalMoves || [];
      reviewState.legalCache[ply] = legal;
      if (state.mode === "review" && !reviewState.branch && getCurrentPly() === ply) {
        state.historyLegalMoves = legal;
        syncBoardInteractivity();
      }
    } catch (_) {}
  }

  function restoreFromReviewBranch(resumePly, slideUci = null, allowSpeak = false) {
    reviewState.branch = null;
    reviewState.branchGen++;
    state.viewPly = resumePly;
    state.selectedSq = null;
    state.hoverCandMove = null;
    state.enginePvArrows = [];
    if (els.coachResetLineBtn && !reviewState.followUpBoard) {
      els.coachResetLineBtn.classList.add("hidden");
    }
    if (slideUci) {
      queueSlideForUci(slideUci, true);
    }
    updateStatus();
    updateReviewPlyPanel(allowSpeak);
    renderBoard();
    ensureReviewLegalMoves(resumePly);
  }

  function updateReviewBranchPanel() {
    const br = reviewState.branch;
    if (!br || state.mode !== "review") return;
    const parts = [];
    for (let i = 0; i < br.cursor; i++) {
      const absPly = br.branchPly + i;
      const moveNum = Math.floor(absPly / 2) + 1;
      const isWhite = absPly % 2 === 0;
      const san = br.sanMoves[i] || br.moves[i] || "";
      if (isWhite) {
        parts.push(`${moveNum}.${san}`);
      } else if (i === 0) {
        parts.push(`${moveNum}...${san}`);
      } else {
        parts.push(san);
      }
    }
    const lineText = parts.join(" ");
    const lastSan = br.sanMoves[br.cursor - 1] || br.moves[br.cursor - 1] || "";
    if (els.coachTopicBadge) els.coachTopicBadge.textContent = "Analysis Line";
    if (els.coachHeadline) els.coachHeadline.textContent = `Testing: ${lastSan}`;
    if (els.coachBody) {
      els.coachBody.textContent = lineText
        ? `Line from move ${Math.floor(br.branchPly / 2) + 1}: ${lineText} — arrow back (<) to return to the game.`
        : "Play moves to explore a line, or arrow back (<) to return to the game.";
    }
    if (els.coachShowLineBtn) els.coachShowLineBtn.classList.add("hidden");
    if (els.coachResetLineBtn) els.coachResetLineBtn.classList.remove("hidden");
  }

  async function fetchBranchEngineLines() {
    const br = reviewState.branch;
    if (state.mode !== "review" || !br || br.cursor <= 0) return;
    const gen = ++reviewState.branchGen;
    const cursor = br.cursor;
    const curStatus = (br.statusHistory && br.statusHistory[cursor]) || "playing";
    if (curStatus !== "playing") {
      state.enginePvArrows = [];
      els.engineLinesDepthBadge.textContent = "Game Over";
      els.engineLinesBody.innerHTML = "";
      if (curStatus === "checkmate") {
        const winnerSign = getDisplayedTurn() === "w" ? -1 : 1;
        updateEvalVisuals(null, winnerSign);
        if (els.coachEvalPill) els.coachEvalPill.textContent = winnerSign > 0 ? "+M0" : "-M0";
      }
      renderArrow();
      return;
    }
    els.engineLinesDepthBadge.textContent = "Calculating...";
    try {
      const res = await postJson("/api/engine_lines", {
        fen: br.baseFen,
        moves: br.moves.slice(0, cursor),
        multiPv: 3,
        movetime: 320,
      });
      if (state.mode !== "review" || reviewState.branch !== br || reviewState.branchGen !== gen || br.cursor !== cursor) {
        return;
      }
      const turn = (res.state && res.state.turn) || getDisplayedTurn();
      els.engineLinesDepthBadge.textContent = res.depth ? `Depth ${res.depth}` : "Depth -";
      if (res.evalMate !== null && res.evalMate !== undefined) {
        const mSign = res.evalMate * (turn === "w" ? 1 : -1);
        updateEvalVisuals(null, mSign);
        if (els.coachEvalPill) els.coachEvalPill.textContent = `${mSign > 0 ? "+" : "-"}M${Math.abs(mSign)}`;
      } else if (res.evalCp !== null && res.evalCp !== undefined) {
        const wCp = res.evalCp * (turn === "w" ? 1 : -1);
        updateEvalVisuals(wCp, null);
        const val = wCp / 100;
        if (els.coachEvalPill) els.coachEvalPill.textContent = `${val >= 0 ? "+" : ""}${val.toFixed(2)}`;
      }
      const pvLines = res.pvLines || [];
      const curFen = (res.state && res.state.fen) || getDisplayedFen();
      state.enginePvArrows = pvLines[0] && pvLines[0].move ? [{ rank: 1, move: pvLines[0].move }] : [];
      renderReviewEngineLinesTable(pvLines, turn, curFen, null);
      renderArrow();
    } catch (_) {}
  }

  function stepHistory(delta) {
    if (state.busy) return;
    if (state.mode === "review" && reviewState.branch) {
      const br = reviewState.branch;
      if (delta < 0) {
        if (br.cursor > 1) {
          const undoUci = br.moves[br.cursor - 1];
          br.cursor -= 1;
          br.legalMoves = (br.legalHistory && br.legalHistory[br.cursor]) || [];
          state.selectedSq = null;
          state.hoverCandMove = null;
          queueSlideForUci(undoUci, true);
          updateStatus();
          updateReviewBranchPanel();
          renderBoard();
          fetchBranchEngineLines();
        } else {
          restoreFromReviewBranch(br.branchPly, br.moves[0] || null, false);
        }
        return;
      }
      if (delta > 0 && br.cursor < br.moves.length) {
        const redoUci = br.moves[br.cursor];
        br.cursor += 1;
        br.legalMoves = (br.legalHistory && br.legalHistory[br.cursor]) || [];
        state.selectedSq = null;
        state.hoverCandMove = null;
        queueSlideForUci(redoUci, false);
        updateStatus();
        updateReviewBranchPanel();
        renderBoard();
        fetchBranchEngineLines();
        return;
      }
      return;
    }
    jumpToPly(getCurrentPly() + delta);
  }

  async function jumpToPly(targetPly) {
    if (state.busy) return;
    const hadFollowUp = Boolean(reviewState.followUpBoard);
    const hadBranch = Boolean(reviewState.branch);
    stopCoachFollowUp(false);
    if (reviewState.branch) {
      reviewState.branch = null;
      reviewState.branchGen++;
      state.enginePvArrows = [];
      state.hoverCandMove = null;
    }
    const prevPly = getCurrentPly();
    const maxPly = state.moves.length;
    const clamped = Math.max(0, Math.min(maxPly, targetPly));
    if (clamped === prevPly && !hadFollowUp && !hadBranch) return;

    if (clamped === prevPly + 1 && state.moves[clamped - 1]) {
      queueSlideForUci(state.moves[clamped - 1], false);
    } else if (clamped === prevPly - 1 && state.moves[prevPly - 1]) {
      queueSlideForUci(state.moves[prevPly - 1], true);
    } else {
      state.pendingSlideMoves = [];
    }

    if (clamped >= maxPly && state.mode !== "review") {
      state.viewPly = null;
      state.historyLegalMoves = null;
      state.historyInCheck = false;
      state.historyStatus = null;
    } else {
      state.viewPly = clamped;
      state.historyLegalMoves = null;
      state.historyInCheck = false;
      state.historyStatus = null;
    }
    state.selectedSq = null;
    updateStatus();
    if (state.mode === "review") {
      updateReviewPlyPanel();
      if (clamped > 0 && reviewState.data && reviewState.data.moves[clamped - 1]) {
        const revMv = reviewState.data.moves[clamped - 1];
        const isMateMove = revMv.statusAfter === "checkmate" || (revMv.san && revMv.san.endsWith("#"));
        if (isMateMove) {
          playCheckmateSound();
        } else if (revMv.classification === "brilliant") {
          playBrilliantChime();
        } else if (revMv.classification === "great") {
          playGreatChime();
        } else if (clamped === prevPly + 1) {
          playWoodMove(0, revMv.classification === "blunder" ? 0.8 : 1.05);
        }
      }
    }
    renderBoard();

    if (state.viewPly !== null && state.mode === "review") {
      ensureReviewLegalMoves(state.viewPly);
    } else if (state.viewPly !== null && state.mode === "analysis") {
      const requestedPly = state.viewPly;
      try {
        const st = await postJson("/api/state", {
          fen: state.startFen,
          moves: state.moves.slice(0, requestedPly),
        });
        if (state.viewPly === requestedPly) {
          state.historyLegalMoves = st.legalMoves || [];
          state.historyInCheck = Boolean(st.incheck);
          const prevHistStatus = state.historyStatus;
          state.historyStatus = st.status || null;
          if (state.historyStatus === "checkmate" && prevHistStatus !== "checkmate") {
            playCheckmateSound();
          }
          syncBoardInteractivity();
        }
      } catch (_) {}
    }
  }

  function canHumanMoveCurrentSide() {
    if (state.mode === "review") {
      if (state.busy || !reviewState.data) return false;
      if (reviewState.branch) {
        const curStatus = (reviewState.branch.statusHistory && reviewState.branch.statusHistory[reviewState.branch.cursor]) || "playing";
        return curStatus === "playing" && Array.isArray(reviewState.branch.legalMoves) && reviewState.branch.legalMoves.length > 0;
      }
      return Array.isArray(state.historyLegalMoves) && state.historyLegalMoves.length > 0;
    }
    if (state.mode === "free") return !state.busy;
    if (state.busy) return false;
    if (isViewingHistory()) {
      return state.mode === "analysis" && Array.isArray(state.historyLegalMoves);
    }
    if (state.status !== "playing") return false;
    return state.mode === "analysis" || state.turn === state.humanColor;
  }

  function guessFreeCastling(board) {
    let c = "";
    if (board[0][4] === "K" && board[0][7] === "R") c += "K";
    if (board[0][4] === "K" && board[0][0] === "R") c += "Q";
    if (board[7][4] === "k" && board[7][7] === "r") c += "k";
    if (board[7][4] === "k" && board[7][0] === "r") c += "q";
    return c || "-";
  }

  function renderFreeBankRow(container, pieces) {
    container.innerHTML = "";
    for (const tool of pieces) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "bank-piece" + (freeState.selectedTool === tool ? " active" : "");
      btn.innerHTML = PIECE_SVGS[tool];
      btn.title = `Drag to board or click to place (${tool})`;
      btn.draggable = true;
      btn.addEventListener("dragstart", (ev) => {
        freeState.draggingFromSq = null;
        ev.dataTransfer.setData("text/plain", "PALETTE:" + tool);
      });
      btn.addEventListener("click", () => {
        freeState.selectedTool = freeState.selectedTool === tool ? null : tool;
        state.selectedSq = null;
        renderFreeBanks();
        renderBoard();
      });
      container.appendChild(btn);
    }
  }

  function renderFreeBanks() {
    const blackPieces = ["k", "q", "r", "b", "n", "p"];
    const whitePieces = ["K", "Q", "R", "B", "N", "P"];
    const topPieces = state.flipped ? whitePieces : blackPieces;
    const bottomPieces = state.flipped ? blackPieces : whitePieces;
    renderFreeBankRow(els.freeBankTop, topPieces);
    renderFreeBankRow(els.freeBankBottom, bottomPieces);
    els.freeModeMoveBtn.classList.toggle("active", freeState.selectedTool === null);
    els.freeModeEraseBtn.classList.toggle("active", freeState.selectedTool === "ERASE");
  }

  function syncFreeTurnRadios() {
    els.freeTurnWhite.checked = freeState.turn === "w";
    els.freeTurnBlack.checked = freeState.turn === "b";
  }

  async function commitFreeBoard(lastMoveHint = null, isCaptureSound = false) {
    const fen = buildFenFromBoard(freeState.board, freeState.turn, guessFreeCastling(freeState.board));
    if (isCaptureSound) playChessComCapture();
    else playWoodMove(0, 1.0);

    state.startFen = fen;
    state.fen = fen;
    state.moves = [];
    state.sanMoves = [];
    state.fenHistory = [fen];
    state.viewPly = null;
    state.historyLegalMoves = null;
    state.turn = freeState.turn;
    state.lastMove = lastMoveHint;
    state.suggestedMove = null;
    state.sfBestMove = null;
    state.hoverCandMove = null;
    state.rankedArrows = [];
    state.evalHistory = [0];
    state.selectedSq = null;
    syncFreeTurnRadios();
    if (lastMoveHint) {
      queueSlideForUci(lastMoveHint, false);
    }
    state.lastMoveMeta = isCaptureSound ? { isCapture: true } : null;
    state.animateLastMoveFx = Boolean(lastMoveHint && isCaptureSound);
    renderBoard();
    updateHeaderLabels();

    try {
      const st = await postJson("/api/state", { fen, moves: [] });
      if (state.mode !== "free") return;
      freeState.setupError = null;
      els.freeSetupHint.classList.add("hidden");
      els.freeHintSwitchBtn.classList.add("hidden");
      state.startFen = st.fen;
      const oldStatus = state.status;
      applyState(st, true);
      if (st.status === "checkmate" && oldStatus !== "checkmate") {
        playCheckmateSound();
      }
      if (st.status === "playing") {
        await refreshAnalysisPanels(false);
      }
    } catch (err) {
      if (state.mode !== "free") return;
      freeState.setupError = err.message;
      state.status = "setup_invalid";
      state.legalMoves = [];
      state.incheck = false;
      els.freeSetupHintText.textContent = err.message;
      els.freeSetupHint.classList.remove("hidden");
      const canSwitchTurn = err.message.toLowerCase().includes("switch side");
      els.freeHintSwitchBtn.textContent = `Switch to ${freeState.turn === "w" ? "Black" : "White"}`;
      els.freeHintSwitchBtn.classList.toggle("hidden", !canSwitchTurn);
      updateStatus();
      renderBoard();
    }
  }

  function updateHeaderLabels() {
    const pers = els.personalitySelect.value;
    const elo = els.limitStrengthToggle.checked ? els.eloSlider.value : "Full";
    const modeLabel = els.humanStyleToggle.checked ? `${pers} · ${elo}` : "Pure Stockfish";
    const topIsBlack = !state.flipped;

    if (state.mode === "review" && reviewState.data) {
      const h = reviewState.data.headers || {};
      const wLabel = `${h.white || "White"}${h.whiteElo ? ` (${h.whiteElo})` : ""}`;
      const bLabel = `${h.black || "Black"}${h.blackElo ? ` (${h.blackElo})` : ""}`;
      els.topAvatar.textContent = topIsBlack ? "♚" : "♔";
      els.bottomAvatar.textContent = topIsBlack ? "♔" : "♚";
      els.topPlayerName.textContent = topIsBlack ? bLabel : wLabel;
      els.bottomPlayerName.textContent = topIsBlack ? wLabel : bLabel;
    } else if (state.mode === "analysis" || state.mode === "free" || state.mode === "review") {
      const tag = state.mode === "free" ? "Free Board" : state.mode === "review" ? "Game Review" : "Free Play";
      els.topAvatar.textContent = topIsBlack ? "♚" : "♔";
      els.bottomAvatar.textContent = topIsBlack ? "♔" : "♚";
      els.topPlayerName.textContent = `${topIsBlack ? "Black" : "White"} · ${tag} (${modeLabel})`;
      els.bottomPlayerName.textContent = `${topIsBlack ? "White" : "Black"} · ${tag} (${modeLabel})`;
    } else if ((topIsBlack && state.humanColor === "w") || (!topIsBlack && state.humanColor === "b")) {
      els.topAvatar.textContent = "🔥";
      els.bottomAvatar.textContent = "♟";
      els.topPlayerName.textContent = `HumanFish (${modeLabel})`;
      els.bottomPlayerName.textContent = `You (${state.humanColor === "w" ? "White" : "Black"})`;
    } else {
      els.topAvatar.textContent = "♟";
      els.bottomAvatar.textContent = "🔥";
      els.bottomPlayerName.textContent = `HumanFish (${modeLabel})`;
      els.topPlayerName.textContent = `You (${state.humanColor === "w" ? "White" : "Black"})`;
    }

    const topColor = topIsBlack ? "b" : "w";
    const bottomColor = topIsBlack ? "w" : "b";
    const activeTurn = getDisplayedTurn();
    els.topPlayerBar.classList.toggle("active-turn", (isViewingHistory() || state.status === "playing") && activeTurn === topColor);
    els.bottomPlayerBar.classList.toggle("active-turn", (isViewingHistory() || state.status === "playing") && activeTurn === bottomColor);

    const mat = computeMaterialAndCaptured(getDisplayedFen());
    if (topIsBlack) {
      els.topCaptured.textContent = mat.missingWhite;
      els.bottomCaptured.textContent = mat.missingBlack;
      els.topMatAdv.textContent = mat.diffWhite < 0 ? `+${-mat.diffWhite}` : "";
      els.topMatAdv.classList.toggle("hidden", mat.diffWhite >= 0);
      els.bottomMatAdv.textContent = mat.diffWhite > 0 ? `+${mat.diffWhite}` : "";
      els.bottomMatAdv.classList.toggle("hidden", mat.diffWhite <= 0);
    } else {
      els.topCaptured.textContent = mat.missingBlack;
      els.bottomCaptured.textContent = mat.missingWhite;
      els.topMatAdv.textContent = mat.diffWhite > 0 ? `+${mat.diffWhite}` : "";
      els.topMatAdv.classList.toggle("hidden", mat.diffWhite <= 0);
      els.bottomMatAdv.textContent = mat.diffWhite < 0 ? `+${-mat.diffWhite}` : "";
      els.bottomMatAdv.classList.toggle("hidden", mat.diffWhite >= 0);
    }
  }

  function updateStatus() {
    const side = state.turn === "w" ? "White" : "Black";
    let text = `${side} to move`;
    if (state.status === "setup_invalid") {
      text = "Setup position incomplete";
    } else if (state.status === "checkmate") {
      const winner = state.turn === "w" ? "Black" : "White";
      text = `Checkmate · ${winner} wins!`;
    } else if (state.status === "timeout") {
      text = `Flagged (Timeout) · ${state.endReasonWinner} wins!`;
    } else if (state.status === "resigned") {
      text = `Resigned · ${state.endReasonWinner} wins!`;
    } else if (state.status === "stalemate") {
      text = "Stalemate · Draw";
    } else if (state.status === "draw") {
      text = "Draw (50-move / repetition / insufficient material)";
    } else if (state.incheck) {
      text += " (Check!)";
    }
    els.statusBadge.textContent = text;
    els.statusBadge.classList.toggle("finished", state.status !== "playing");
    els.resignBtn.disabled = state.status !== "playing";

    if (state.status === "setup_invalid") {
      els.turnIndicator.textContent = "Arrange pieces";
    } else if (state.status !== "playing") {
      els.turnIndicator.textContent = "Game Over";
      stopClockInterval();
    } else if (state.mode === "review") {
      if (reviewState.branch && reviewState.branch.cursor > 0) {
        const dispSide = getDisplayedTurn() === "w" ? "White" : "Black";
        els.turnIndicator.textContent = `Try Line · ${dispSide}`;
      } else {
        els.turnIndicator.textContent = reviewState.data ? `Review · ${side}` : "Load PGN";
      }
    } else if (state.mode === "free") {
      els.turnIndicator.textContent = `${side} (Free Drag)`;
    } else if (state.mode === "analysis") {
      els.turnIndicator.textContent = `${side} (Both Sides)`;
    } else {
      els.turnIndicator.textContent = state.turn === state.humanColor ? "Your turn" : "Engine turn";
    }

    const viewingHist = isViewingHistory();
    const curPly = getCurrentPly();
    const maxPly = state.moves.length;

    els.fenInput.value = getDisplayedFen();
    els.playSuggestedBtn.classList.toggle("hidden", viewingHist || !state.suggestedMove || state.status !== "playing");
    if (els.openingBadge) {
      const op = detectOpeningName();
      els.openingBadge.textContent = op;
      els.openingBadge.title = op;
    }
    const branchActive = state.mode === "review" && Boolean(reviewState.branch && reviewState.branch.cursor > 0);
    els.navPlyLabel.textContent = branchActive
      ? `Try +${reviewState.branch.cursor}/${reviewState.branch.moves.length}`
      : `Move ${curPly} / ${maxPly}`;
    els.navStartBtn.disabled = curPly === 0 && !branchActive;
    els.navPrevBtn.disabled = branchActive ? false : curPly === 0;
    els.navNextBtn.disabled = branchActive ? reviewState.branch.cursor >= reviewState.branch.moves.length : curPly >= maxPly;
    els.navEndBtn.disabled = !branchActive && curPly >= maxPly;
    if (els.reviewNavPlyLabel) {
      els.reviewNavPlyLabel.textContent = branchActive
        ? `Try +${reviewState.branch.cursor}/${reviewState.branch.moves.length}`
        : `Move ${curPly} / ${maxPly}`;
      els.reviewNavStartBtn.disabled = curPly === 0 && !branchActive;
      els.reviewNavPrevBtn.disabled = branchActive ? false : curPly === 0;
      els.reviewNavNextBtn.disabled = branchActive ? reviewState.branch.cursor >= reviewState.branch.moves.length : curPly >= maxPly;
      els.reviewNavEndBtn.disabled = !branchActive && curPly >= maxPly;
    }
    updateHeaderLabels();
    updateClockUI();
    renderEvalGraph();
    renderMoves();
  }

  function renderMoveGrid(container) {
    if (!container) return;
    const displayMoves = state.sanMoves.length === state.moves.length ? state.sanMoves : state.moves;
    const activePly = getCurrentPly();
    container.innerHTML = "";
    let activeCell = null;
    for (let i = 0; i < displayMoves.length; i += 2) {
      const num = document.createElement("div");
      num.className = "move-num";
      num.textContent = `${i / 2 + 1}.`;

      const w = document.createElement("div");
      const wPly = i + 1;
      w.className = "move-cell" + (wPly === activePly ? " active-ply" : "");
      w.textContent = displayMoves[i] || "";
      if (state.mode === "review" && reviewState.data && reviewState.data.moves[wPly - 1]) {
        const clsKey = reviewState.data.moves[wPly - 1].classification;
        const meta = REVIEW_CLASS_MAP[clsKey];
        if (meta) {
          const tag = document.createElement("span");
          tag.className = `move-grade-tag cls-${clsKey}`;
          tag.textContent = meta.badge;
          w.appendChild(tag);
        }
      }
      w.addEventListener("click", () => jumpToPly(wPly));
      if (wPly === activePly) activeCell = w;

      const b = document.createElement("div");
      if (displayMoves[i + 1]) {
        const bPly = i + 2;
        b.className = "move-cell" + (bPly === activePly ? " active-ply" : "");
        b.textContent = displayMoves[i + 1];
        if (state.mode === "review" && reviewState.data && reviewState.data.moves[bPly - 1]) {
          const clsKey = reviewState.data.moves[bPly - 1].classification;
          const meta = REVIEW_CLASS_MAP[clsKey];
          if (meta) {
            const tag = document.createElement("span");
            tag.className = `move-grade-tag cls-${clsKey}`;
            tag.textContent = meta.badge;
            b.appendChild(tag);
          }
        }
        b.addEventListener("click", () => jumpToPly(bPly));
        if (bPly === activePly) activeCell = b;
      }
      container.append(num, w, b);
    }
    if (activeCell) {
      const targetTop = activeCell.offsetTop - container.offsetTop;
      const cellH = activeCell.offsetHeight || 24;
      const boxH = container.clientHeight;
      if (targetTop < container.scrollTop) {
        container.scrollTop = targetTop;
      } else if (targetTop + cellH > container.scrollTop + boxH) {
        container.scrollTop = targetTop + cellH - boxH;
      }
    } else {
      container.scrollTop = container.scrollHeight;
    }
  }

  function renderMoves() {
    renderMoveGrid(els.moveList);
    if (state.mode === "review") {
      renderMoveGrid(els.reviewMoveList);
    }
  }

  function legalMovesFrom(sq) {
    return getActiveLegalMoves().filter((m) => m.startsWith(sq));
  }

  function syncBoardInteractivity() {
    const dispFen = getDisplayedFen();
    const dispTurn = getDisplayedTurn();
    const viewingHist = isViewingHistory();
    const curPly = getCurrentPly();
    const followActive = state.mode === "review" && Boolean(reviewState.followUpBoard);
    const branchActive = state.mode === "review" && !followActive && Boolean(reviewState.branch && reviewState.branch.cursor > 0);
    const br = branchActive ? reviewState.branch : null;
    const isReviewMate = followActive
      ? reviewState.followUpBoard.status === "checkmate"
      : branchActive
        ? Boolean(br.statusHistory && br.statusHistory[br.cursor] === "checkmate")
        : state.mode === "review" &&
          reviewState.data &&
          ((Array.isArray(reviewState.data.statusHistory) && reviewState.data.statusHistory[curPly] === "checkmate") ||
            (curPly > 0 && reviewState.data.moves[curPly - 1] && reviewState.data.moves[curPly - 1].san && reviewState.data.moves[curPly - 1].san.endsWith("#")));
    const isReviewInCheck = followActive
      ? Boolean(reviewState.followUpBoard.incheck)
      : branchActive
        ? Boolean(br.incheckHistory && br.incheckHistory[br.cursor])
        : state.mode === "review" &&
          reviewState.data &&
          Array.isArray(reviewState.data.incheckHistory) &&
          Boolean(reviewState.data.incheckHistory[curPly]);
    const isCheckmatedPos =
      state.mode === "review"
        ? Boolean(isReviewMate)
        : viewingHist
          ? state.historyStatus === "checkmate"
          : state.status === "checkmate";
    const dispInCheck = state.mode === "review" ? isReviewInCheck : viewingHist ? state.historyInCheck : state.incheck;
    const board = parseBoard(dispFen);
    const canMove = canHumanMoveCurrentSide();

    for (const sqEl of els.board.querySelectorAll(".square")) {
      const sq = sqEl.dataset.sq;
      if (!sq) continue;
      const f = FILES.indexOf(sq[0]);
      const r = parseInt(sq[1], 10) - 1;
      const piece = board[r] ? board[r][f] : null;
      const isMatedKing = isCheckmatedPos && ((dispTurn === "w" && piece === "K") || (dispTurn === "b" && piece === "k"));
      sqEl.classList.toggle("sq-checkmated-fx", isMatedKing);
      sqEl.classList.toggle("in-check", !isMatedKing && Boolean(dispInCheck) && ((dispTurn === "w" && piece === "K") || (dispTurn === "b" && piece === "k")));
      const pieceEl = sqEl.querySelector(".piece");
      if (pieceEl && piece) {
        const isOwnTurnPiece =
          state.mode === "free" ||
          (dispTurn === "w" && piece === piece.toUpperCase()) ||
          (dispTurn === "b" && piece === piece.toLowerCase());
        pieceEl.draggable = canMove && isOwnTurnPiece;
        pieceEl.classList.toggle("king-fallen", isMatedKing);
      }
      if (isMatedKing && !sqEl.querySelector(".sq-mate-badge")) {
        const mateChip = document.createElement("div");
        mateChip.className = "sq-mate-badge";
        mateChip.textContent = "#";
        mateChip.title = "Checkmate!";
        sqEl.appendChild(mateChip);
      }
    }
  }

  function renderBoard() {
    const dispFen = getDisplayedFen();
    const dispTurn = getDisplayedTurn();
    const viewingHist = isViewingHistory();
    const curPly = getCurrentPly();
    const followActive = state.mode === "review" && Boolean(reviewState.followUpBoard);
    const branchActive = state.mode === "review" && !followActive && Boolean(reviewState.branch && reviewState.branch.cursor > 0);
    const br = branchActive ? reviewState.branch : null;
    const dispLastMove = followActive
      ? reviewState.followUpBoard.lastMove
      : branchActive
        ? br.moves[br.cursor - 1]
        : curPly > 0
          ? state.moves[curPly - 1]
          : null;
    const isReviewMate = followActive
      ? reviewState.followUpBoard.status === "checkmate"
      : branchActive
        ? Boolean(br.statusHistory && br.statusHistory[br.cursor] === "checkmate")
        : state.mode === "review" &&
          reviewState.data &&
          ((Array.isArray(reviewState.data.statusHistory) && reviewState.data.statusHistory[curPly] === "checkmate") ||
            (curPly > 0 && reviewState.data.moves[curPly - 1] && reviewState.data.moves[curPly - 1].san && reviewState.data.moves[curPly - 1].san.endsWith("#")));
    const isReviewInCheck = followActive
      ? Boolean(reviewState.followUpBoard.incheck)
      : branchActive
        ? Boolean(br.incheckHistory && br.incheckHistory[br.cursor])
        : state.mode === "review" &&
          reviewState.data &&
          Array.isArray(reviewState.data.incheckHistory) &&
          Boolean(reviewState.data.incheckHistory[curPly]);
    const isCheckmatedPos =
      state.mode === "review"
        ? Boolean(isReviewMate)
        : viewingHist
          ? state.historyStatus === "checkmate"
          : state.status === "checkmate";
    const dispInCheck = state.mode === "review" ? isReviewInCheck : viewingHist ? state.historyInCheck : state.incheck;
    const board = parseBoard(dispFen);
    els.board.innerHTML = "";
    const animPieces = [];
    const slideMap = new Map();
    for (const sm of state.pendingSlideMoves || []) {
      slideMap.set(sm.to, sm.from);
    }
    const sqScreenPos = (sq) => {
      const f = FILES.indexOf(sq[0]);
      const r = parseInt(sq[1], 10) - 1;
      return {
        col: state.flipped ? 7 - f : f,
        row: state.flipped ? r : 7 - r,
      };
    };
    const targets = new Map();
    if (state.selectedSq) {
      for (const m of legalMovesFrom(state.selectedSq)) {
        const to = m.slice(2, 4);
        if (!targets.has(to)) targets.set(to, []);
        targets.get(to).push(m);
      }
    }

    for (let rIdx = 0; rIdx < 8; rIdx++) {
      const rank = state.flipped ? rIdx : 7 - rIdx;
      for (let fIdx = 0; fIdx < 8; fIdx++) {
        const file = state.flipped ? 7 - fIdx : fIdx;
        const sq = coordsToSquare(file, rank);
        const isLight = (file + rank) % 2 === 1;
        const sqEl = document.createElement("div");
        sqEl.className = `square ${isLight ? "light" : "dark"}${rIdx === 0 ? " sq-top-edge" : ""}`;
        sqEl.dataset.sq = sq;

        if (dispLastMove && (dispLastMove.slice(0, 2) === sq || dispLastMove.slice(2, 4) === sq)) {
          sqEl.classList.add("last-move");
        }
        if (!viewingHist && state.suggestedMove && (state.suggestedMove.slice(0, 2) === sq || state.suggestedMove.slice(2, 4) === sq)) {
          sqEl.classList.add("suggested-sq");
        }
        if (state.selectedSq === sq) {
          sqEl.classList.add("selected");
        }
        if (state.annotatedSquares.has(sq)) {
          sqEl.classList.add("annotated");
        }

        const piece = board[rank][file];
        const isMatedKing =
          isCheckmatedPos && ((dispTurn === "w" && piece === "K") || (dispTurn === "b" && piece === "k"));
        if (isMatedKing) {
          sqEl.classList.add("sq-checkmated-fx");
        } else if (dispInCheck && ((dispTurn === "w" && piece === "K") || (dispTurn === "b" && piece === "k"))) {
          sqEl.classList.add("in-check");
        }

        if (fIdx === 0) {
          const rk = document.createElement("span");
          rk.className = "coord-rank";
          rk.textContent = String(rank + 1);
          sqEl.appendChild(rk);
        }
        if (rIdx === 7) {
          const fl = document.createElement("span");
          fl.className = "coord-file";
          fl.textContent = FILES[file];
          sqEl.appendChild(fl);
        }

        if (piece) {
          const pieceEl = document.createElement("div");
          pieceEl.className = "piece" + (isMatedKing ? " king-fallen" : "");
          pieceEl.innerHTML = PIECE_SVGS[piece];
          const isOwnTurnPiece =
            state.mode === "free" ||
            (dispTurn === "w" && piece === piece.toUpperCase()) ||
            (dispTurn === "b" && piece === piece.toLowerCase());
          pieceEl.draggable = canHumanMoveCurrentSide() && isOwnTurnPiece;
          pieceEl.addEventListener("dragstart", (ev) => {
            if (!pieceEl.draggable) {
              ev.preventDefault();
              return;
            }
            state.selectedSq = sq;
            if (state.mode === "free") {
              freeState.draggingFromSq = sq;
            }
            ev.dataTransfer.setData("text/plain", sq);
            setTimeout(() => {
              if (state.mode !== "free") renderBoard();
            }, 0);
          });
          pieceEl.addEventListener("dragend", (ev) => {
            if (state.mode !== "free" || freeState.draggingFromSq !== sq) return;
            freeState.draggingFromSq = null;
            const rect = els.board.getBoundingClientRect();
            const hasCoords = ev.clientX !== 0 || ev.clientY !== 0;
            const outside =
              hasCoords &&
              (ev.clientX < rect.left ||
                ev.clientX > rect.right ||
                ev.clientY < rect.top ||
                ev.clientY > rect.bottom);
            if (outside) {
              const fromFile = FILES.indexOf(sq[0]);
              const fromRank = parseInt(sq[1], 10) - 1;
              if (freeState.board[fromRank][fromFile]) {
                freeState.board[fromRank][fromFile] = null;
                commitFreeBoard(null, false);
              }
            }
          });
          pieceEl.addEventListener("drop", (ev) => {
            // noop - handled on sqEl
          });
          if (slideMap.has(sq)) {
            const fromSq = slideMap.get(sq);
            const pFrom = sqScreenPos(fromSq);
            const pTo = sqScreenPos(sq);
            const dxPct = (pFrom.col - pTo.col) * (100 / 0.85);
            const dyPct = (pFrom.row - pTo.row) * (100 / 0.85);
            if (dxPct !== 0 || dyPct !== 0) {
              pieceEl.style.transform = `translate(${dxPct.toFixed(2)}%, ${dyPct.toFixed(2)}%)`;
              pieceEl.classList.add("sliding");
              animPieces.push(pieceEl);
            }
          }
          sqEl.appendChild(pieceEl);
        }

        if (targets.has(sq)) {
          const marker = document.createElement("div");
          marker.className = piece ? "legal-ring" : "legal-dot";
          sqEl.appendChild(marker);
        }

        if (isMatedKing) {
          const mateChip = document.createElement("div");
          mateChip.className = "sq-mate-badge";
          mateChip.textContent = "#";
          mateChip.title = "Checkmate!";
          sqEl.appendChild(mateChip);
        }

        if (state.animateLastMoveFx && dispLastMove && dispLastMove.slice(2, 4) === sq) {
          if (state.lastBrilliantSq === sq) {
            sqEl.classList.add("sq-brilliant-fx");
            for (const [sx, sy] of [[-16, -14], [18, -12], [-14, 16], [16, 14]]) {
              const sp = document.createElement("span");
              sp.className = "brilliant-spark";
              sp.style.setProperty("--sx", `${sx}px`);
              sp.style.setProperty("--sy", `${sy}px`);
              sqEl.appendChild(sp);
            }
          } else if (state.lastSacrificeSq === sq) {
            sqEl.classList.add("sq-sac-fx");
          } else if (state.lastGreatSq === sq) {
            sqEl.classList.add("sq-great-fx");
            const greatPill = document.createElement("div");
            greatPill.className = "great-banner-pill";
            greatPill.textContent = "Great!";
            sqEl.appendChild(greatPill);
          } else if (state.lastMoveMeta && state.lastMoveMeta.isCapture) {
            sqEl.classList.add("sq-capture-fx");
          }
        }

        if (state.mode === "review" && !followActive && !branchActive && reviewState.data && curPly > 0) {
          const revMv = reviewState.data.moves[curPly - 1];
          if (revMv && revMv.uci && revMv.uci.slice(2, 4) === sq) {
            const clsMeta = REVIEW_CLASS_MAP[revMv.classification];
            if (clsMeta) {
              if (revMv.classification === "brilliant") {
                sqEl.classList.add("sq-brilliant-fx");
                for (const [sx, sy] of [[-16, -14], [18, -12], [-14, 16], [16, 14]]) {
                  const sp = document.createElement("span");
                  sp.className = "brilliant-spark";
                  sp.style.setProperty("--sx", `${sx}px`);
                  sp.style.setProperty("--sy", `${sy}px`);
                  sqEl.appendChild(sp);
                }
              } else if (revMv.classification === "great") {
                sqEl.classList.add("sq-great-fx");
                const greatPill = document.createElement("div");
                greatPill.className = "great-banner-pill";
                greatPill.textContent = "Great!";
                sqEl.appendChild(greatPill);
              } else if (revMv.classification === "blunder") {
                sqEl.classList.add("sq-blunder-fx");
              }
              const chip = document.createElement("div");
              chip.className = `sq-grade-badge cls-${revMv.classification}`;
              chip.textContent = clsMeta.badge;
              chip.title = `${clsMeta.label}: ${revMv.san}`;
              sqEl.appendChild(chip);
            }
          }
        }

        sqEl.addEventListener("dragover", (ev) => {
          ev.preventDefault();
          if (state.mode === "free") sqEl.classList.add("free-drag-over");
        });
        sqEl.addEventListener("dragleave", () => {
          sqEl.classList.remove("free-drag-over");
        });
        sqEl.addEventListener("drop", (ev) => {
          ev.preventDefault();
          sqEl.classList.remove("free-drag-over");
          freeState.draggingFromSq = null;
          const payload = ev.dataTransfer.getData("text/plain") || state.selectedSq;
          if (!payload) return;
          state.skipNextSlide = true;
          if (state.mode === "free") {
            handleFreeDrop(payload, sq);
          } else {
            handleSquareMove(payload, sq);
          }
        });
        sqEl.addEventListener("mousedown", (ev) => {
          if (ev.button === 2) {
            state._rightDragFrom = sq;
          }
        });
        sqEl.addEventListener("mouseup", (ev) => {
          if (ev.button === 2 && state._rightDragFrom) {
            const fromSq = state._rightDragFrom;
            state._rightDragFrom = null;
            if (fromSq !== sq) {
              state._skipContextSquare = sq;
              const color = ev.shiftKey ? "red" : ev.altKey ? "amber" : "green";
              const idx = state.userArrows.findIndex(
                (a) => a.from === fromSq && a.to === sq && a.color === color
              );
              if (idx >= 0) state.userArrows.splice(idx, 1);
              else state.userArrows.push({ from: fromSq, to: sq, color });
              renderArrow();
            }
          }
        });
        sqEl.addEventListener("contextmenu", (ev) => {
          ev.preventDefault();
          if (state._skipContextSquare === sq) {
            state._skipContextSquare = null;
            return;
          }
          if (state.annotatedSquares.has(sq)) state.annotatedSquares.delete(sq);
          else state.annotatedSquares.add(sq);
          renderBoard();
        });
        sqEl.addEventListener("click", () => handleSquareClick(sq, piece));
        els.board.appendChild(sqEl);
      }
    }
    if (animPieces.length > 0) {
      els.board.getBoundingClientRect();
      requestAnimationFrame(() => {
        for (const pEl of animPieces) {
          pEl.style.transform = "translate(0, 0)";
        }
      });
    }
    state.pendingSlideMoves = [];
    state.animateLastMoveFx = false;
    state.lastSacrificeSq = null;
    state.lastBrilliantSq = null;
    state.lastGreatSq = null;
    renderArrow();
  }

  function handleFreeDrop(payload, toSq) {
    const toFile = FILES.indexOf(toSq[0]);
    const toRank = parseInt(toSq[1], 10) - 1;
    if (toFile < 0 || toRank < 0) return;

    if (payload.startsWith("PALETTE:")) {
      const piece = payload.slice("PALETTE:".length);
      const hadPiece = Boolean(freeState.board[toRank][toFile]);
      freeState.board[toRank][toFile] = piece;
      commitFreeBoard(null, hadPiece);
      return;
    }

    if (payload.length === 2 && FILES.includes(payload[0])) {
      if (payload === toSq) {
        state.selectedSq = null;
        renderBoard();
        return;
      }
      const fromFile = FILES.indexOf(payload[0]);
      const fromRank = parseInt(payload[1], 10) - 1;
      const movingPiece = freeState.board[fromRank][fromFile];
      if (!movingPiece) return;
      const hadTarget = Boolean(freeState.board[toRank][toFile]);
      freeState.board[fromRank][fromFile] = null;
      freeState.board[toRank][toFile] = movingPiece;
      // Switch analyze side to the opponent after moving a piece on the board
      const movedWhite = movingPiece === movingPiece.toUpperCase();
      freeState.turn = movedWhite ? "b" : "w";
      commitFreeBoard(payload + toSq, hadTarget);
    }
  }

  function handleSquareClick(sq, piece) {
    if (state.annotatedSquares.size > 0 || state.userArrows.length > 0) {
      state.annotatedSquares.clear();
      state.userArrows = [];
      renderBoard();
    }
    if (!canHumanMoveCurrentSide()) return;

    if (state.mode === "free") {
      const file = FILES.indexOf(sq[0]);
      const rank = parseInt(sq[1], 10) - 1;
      if (freeState.selectedTool === "ERASE") {
        if (freeState.board[rank][file]) {
          freeState.board[rank][file] = null;
          commitFreeBoard(null, false);
        }
        return;
      }
      if (freeState.selectedTool) {
        const hadPiece = Boolean(freeState.board[rank][file]);
        freeState.board[rank][file] =
          freeState.board[rank][file] === freeState.selectedTool ? null : freeState.selectedTool;
        commitFreeBoard(null, hadPiece && Boolean(freeState.board[rank][file]));
        return;
      }
      // Move mode in Free Board: click any piece then click any destination square
      if (state.selectedSq) {
        if (state.selectedSq === sq) {
          state.selectedSq = null;
          renderBoard();
          return;
        }
        handleFreeDrop(state.selectedSq, sq);
        return;
      }
      if (piece) {
        state.selectedSq = sq;
        renderBoard();
      }
      return;
    }

    if (state.selectedSq) {
      if (state.selectedSq === sq) {
        state.selectedSq = null;
        renderBoard();
        return;
      }
      const candidates = getActiveLegalMoves().filter((m) => m.startsWith(state.selectedSq + sq));
      if (candidates.length > 0) {
        handleSquareMove(state.selectedSq, sq);
        return;
      }
    }

    const dispTurn = getDisplayedTurn();
    const isOwnTurnPiece =
      piece &&
      ((dispTurn === "w" && piece === piece.toUpperCase()) ||
        (dispTurn === "b" && piece === piece.toLowerCase()));
    state.selectedSq = isOwnTurnPiece ? sq : null;
    renderBoard();
  }

  function handleSquareMove(from, to) {
    const candidates = getActiveLegalMoves().filter((m) => m.startsWith(from + to));
    if (candidates.length === 0) {
      state.selectedSq = null;
      renderBoard();
      return;
    }
    if (candidates.length === 1) {
      playHumanMove(candidates[0]);
      return;
    }
    openPromotionModal(candidates);
  }

  function openPromotionModal(candidates) {
    els.promoChoices.innerHTML = "";
    const isWhite = getDisplayedTurn() === "w";
    for (const move of candidates) {
      const promo = move[4];
      const key = isWhite ? promo.toUpperCase() : promo.toLowerCase();
      const btn = document.createElement("button");
      btn.className = "promo-btn";
      btn.innerHTML = PIECE_SVGS[key];
      btn.addEventListener("click", () => {
        els.promotionModal.classList.add("hidden");
        playHumanMove(move);
      });
      els.promoChoices.appendChild(btn);
    }
    els.promotionModal.classList.remove("hidden");
  }

  function applyState(st, skipRender = false) {
    state.fen = st.fen;
    state.turn = st.turn;
    state.incheck = st.incheck;
    state.legalMoves = st.legalMoves;
    state.status = st.status;
    state.sanMoves = st.sanMoves || [];
    state.fenHistory = st.fenHistory || [state.startFen || START_FEN];
    state.viewPly = null;
    state.historyLegalMoves = null;
    state.historyInCheck = false;
    state.historyStatus = null;
    state.selectedSq = null;
    if (state.mode === "free") {
      freeState.board = parseBoard(st.fen);
      freeState.turn = st.turn;
      syncFreeTurnRadios();
    }
    updateStatus();
    if (skipRender) {
      syncBoardInteractivity();
    } else {
      renderBoard();
    }
  }

  async function playReviewBranchMove(uciMove) {
    if (!reviewState.data || state.busy) return;
    const curPly = getCurrentPly();
    if (!reviewState.branch && Array.isArray(reviewState.data.uciMoves) && reviewState.data.uciMoves[curPly] === uciMove) {
      await jumpToPly(curPly + 1);
      return;
    }

    cancelCoachSpeech();
    stopCoachFollowUp(false);
    if (!reviewState.branch) {
      const baseFen = state.fenHistory[curPly] || state.startFen || START_FEN;
      const baseInCheck = Boolean(reviewState.data.incheckHistory && reviewState.data.incheckHistory[curPly]);
      const baseStatus = (reviewState.data.statusHistory && reviewState.data.statusHistory[curPly]) || "playing";
      const baseLegal = listCopy(state.historyLegalMoves || []);
      reviewState.branch = {
        branchPly: curPly,
        baseFen,
        moves: [],
        sanMoves: [],
        fenHistory: [baseFen],
        legalHistory: [baseLegal],
        statusHistory: [baseStatus],
        incheckHistory: [baseInCheck],
        legalMoves: baseLegal,
        cursor: 0,
      };
    }

    const br = reviewState.branch;
    if (br.cursor < br.moves.length) {
      br.moves = br.moves.slice(0, br.cursor);
      br.sanMoves = br.sanMoves.slice(0, br.cursor);
      br.fenHistory = br.fenHistory.slice(0, br.cursor + 1);
      br.legalHistory = br.legalHistory.slice(0, br.cursor + 1);
      br.statusHistory = br.statusHistory.slice(0, br.cursor + 1);
      br.incheckHistory = br.incheckHistory.slice(0, br.cursor + 1);
    }

    br.moves.push(uciMove);
    state.selectedSq = null;
    state.hoverCandMove = null;
    state.enginePvArrows = [];
    queueSlideForUci(uciMove, false);
    state.busy = true;
    let updated = false;
    try {
      const st = await postJson("/api/state", { fen: br.baseFen, moves: br.moves });
      const nextCursor = br.moves.length;
      br.sanMoves = st.sanMoves || [];
      br.fenHistory = st.fenHistory || [br.baseFen];
      br.cursor = nextCursor;
      br.legalMoves = st.legalMoves || [];
      br.legalHistory[nextCursor] = br.legalMoves;
      br.statusHistory[nextCursor] = st.status || "playing";
      br.incheckHistory[nextCursor] = Boolean(st.incheck);
      state.lastMoveMeta = st.lastMoveMeta || null;
      state.lastBrilliantSq = null;
      state.lastSacrificeSq = null;
      state.lastGreatSq = st.lastMoveMeta && st.lastMoveMeta.isCheck ? uciMove.slice(2, 4) : null;
      state.animateLastMoveFx = true;
      playMoveSound(st.lastMoveMeta, st.status);
      updateStatus();
      updateReviewBranchPanel();
      renderBoard();
      updated = true;
      fetchBranchEngineLines();
    } catch (_) {
      br.moves.pop();
    } finally {
      state.busy = false;
      if (updated) syncBoardInteractivity();
      else renderBoard();
    }
  }

  async function playHumanMove(uciMove) {
    if (state.mode === "review") {
      await playReviewBranchMove(uciMove);
      return;
    }
    state.busy = true;
    const moverSide = state.turn;
    if (clockState.enabled && state.mode === "play") {
      const dt = clockState.running ? Math.max(0, performance.now() - clockState.lastTickAt) : 0;
      if (moverSide === "w") {
        clockState.wMs = Math.max(0, clockState.wMs - dt) + clockState.incMs;
      } else {
        clockState.bMs = Math.max(0, clockState.bMs - dt) + clockState.incMs;
      }
      clockState.lastTickAt = performance.now();
    }
    if (isViewingHistory() && state.mode === "analysis") {
      state.moves = state.moves.slice(0, getCurrentPly());
    }
    state.viewPly = null;
    state.historyLegalMoves = null;
    state.annotatedSquares.clear();
    state.moves.push(uciMove);
    state.lastMove = uciMove;
    queueSlideForUci(uciMove, false);
    state.suggestedMove = null;
    state.sfBestMove = null;
    state.hoverCandMove = null;
    els.fenError.classList.add("hidden");
    let didRender = false;
    try {
      const st = await postJson("/api/state", { fen: state.startFen, moves: state.moves });
      state.lastMoveMeta = st.lastMoveMeta || null;
      state.lastBrilliantSq = null;
      state.lastSacrificeSq = null;
      state.lastGreatSq = st.lastMoveMeta && st.lastMoveMeta.isCheck ? uciMove.slice(2, 4) : null;
      state.animateLastMoveFx = true;
      playMoveSound(st.lastMoveMeta, st.status);
      applyState(st);
      didRender = true;
      if (state.status === "playing") {
        ensureClockRunning();
        if (state.mode === "play") {
          await requestEngineMove(false);
        } else {
          await refreshAnalysisPanels(false);
        }
      }
    } finally {
      state.busy = false;
      if (didRender) syncBoardInteractivity();
      else renderBoard();
    }
  }

  function formatEvalWhite(cp, mate, turn) {
    const sign = turn === "w" ? 1 : -1;
    if (mate !== null && mate !== undefined) {
      const m = mate * sign;
      return { text: `${m > 0 ? "+" : "-"}M${Math.abs(m)}`, pos: m > 0, cp: m > 0 ? 600 : -600 };
    }
    const val = ((cp || 0) * sign) / 100;
    return {
      text: `${val >= 0 ? "+" : ""}${val.toFixed(2)}`,
      pos: val >= 0,
      cp: (cp || 0) * sign,
    };
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatPvContinuationHtml(line, startFen, fallbackMoveNum = 1, fallbackTurn = "w") {
    const pvList =
      line && line.pvSan && line.pvSan.length
        ? line.pvSan
        : line && Array.isArray(line.pv) && line.pv.length
          ? line.pv
          : line && (line.san || line.move)
            ? [line.san || line.move]
            : [];
    let turn = fallbackTurn || "w";
    let moveNum = Number(fallbackMoveNum) || 1;
    if (startFen) {
      const parts = String(startFen).trim().split(/\s+/);
      if (parts[1] === "w" || parts[1] === "b") turn = parts[1];
      const parsedNum = parseInt(parts[5] || "", 10);
      if (Number.isFinite(parsedNum) && parsedNum >= 1) moveNum = parsedNum;
    }

    const chunks = [];
    let i = 0;
    while (i < pvList.length) {
      if (turn === "w") {
        const wSan = escapeHtml(pvList[i]);
        const wCls = i === 0 ? "pv-w pv-first" : "pv-w";
        if (i + 1 < pvList.length) {
          const bSan = escapeHtml(pvList[i + 1]);
          chunks.push(
            `<span class="pv-pair"><span class="pv-num">${moveNum}.</span><span class="${wCls}">${wSan}</span><span class="pv-b">${bSan}</span></span>`
          );
          i += 2;
        } else {
          chunks.push(
            `<span class="pv-pair"><span class="pv-num">${moveNum}.</span><span class="${wCls}">${wSan}</span></span>`
          );
          i += 1;
        }
        moveNum += 1;
      } else {
        const bSan = escapeHtml(pvList[i]);
        const bCls = i === 0 ? "pv-b pv-first" : "pv-b";
        chunks.push(
          `<span class="pv-pair"><span class="pv-num">${moveNum}...</span><span class="${bCls}">${bSan}</span></span>`
        );
        i += 1;
        moveNum += 1;
        turn = "w";
      }
    }
    return chunks.join(" ");
  }

  function renderEngineLines(res) {
    const lines = res.pvLines || [];
    state.lastPvLines = lines;
    els.engineLinesDepthBadge.textContent = res.depth ? `Depth ${res.depth}` : "Depth -";
    els.engineLinesBody.innerHTML = "";
    state.enginePvArrows = [];

    const turn = (res.state && res.state.turn) || state.turn;
    const posFen = (res.state && res.state.fen) || getDisplayedFen();
    if (res.evalMate !== null && res.evalMate !== undefined) {
      const sign = turn === "w" ? 1 : -1;
      const mSign = res.evalMate * sign;
      updateEvalVisuals(null, mSign);
      state.evalHistory[state.moves.length] = mSign > 0 ? 600 : -600;
      renderEvalGraph();
    } else if (res.evalCp !== null && res.evalCp !== undefined) {
      const sign = turn === "w" ? 1 : -1;
      const wCp = res.evalCp * sign;
      updateEvalVisuals(wCp, null);
      state.evalHistory[state.moves.length] = wCp;
      renderEvalGraph();
    }

    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      const rank = line.rank || i + 1;
      if (rank <= 5) {
        state.enginePvArrows.push({ rank, move: line.move, san: line.san || line.move });
      }
      const ev = formatEvalWhite(line.scoreCp, line.scoreMate, turn);
      const pvStr = (line.pvSan && line.pvSan.length ? line.pvSan : line.pv || []).join(" ");
      const pvHtml = formatPvContinuationHtml(line, posFen, 1, turn);
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><span class="rank-pill r${Math.min(5, rank)}">${rank}</span></td>
        <td><span class="pv-eval ${ev.pos ? "pos" : "neg"}">${ev.text}</span></td>
        <td class="pv-cont" title="${escapeHtml(pvStr)}">${pvHtml}</td>
      `;
      tr.addEventListener("mouseenter", () => {
        state.hoverCandMove = line.move;
        renderArrow();
      });
      tr.addEventListener("mouseleave", () => {
        state.hoverCandMove = null;
        renderArrow();
      });
      els.engineLinesBody.appendChild(tr);
    }
    renderArrow();
  }

  async function fetchEngineLines(forceCount = null) {
    if (state.mode === "play" || state.mode === "review" || state.status !== "playing") return;
    const reqId = ++state.linesRequestId;
    const wantArrows = forceCount || parseInt((els.arrowCountSelect && els.arrowCountSelect.value) || "3", 10) || 3;
    const multiPv = Math.max(5, wantArrows);
    try {
      const res = await postJson("/api/engine_lines", {
        fen: state.startFen,
        moves: state.moves,
        multiPv,
        movetime: 350,
      });
      if (reqId !== state.linesRequestId || state.mode === "play") return;
      renderEngineLines(res);
    } catch (_) {}
  }

  function syncArrowControlsUI() {
    if (!els.arrowSourceSelect || !els.arrowCountSelect) return;
    els.arrowCountSelect.disabled = false;
    const isPersonality = els.arrowSourceSelect.value === "personality";
    els.arrowCountSelect.title = isPersonality
      ? "Number of top personality moves to show as numbered arrows"
      : "Number of best Stockfish moves to show as numbered arrows";
  }

  async function refreshAnalysisPanels(forceCalculate = false) {
    if (state.mode === "play" || state.mode === "review" || state.status !== "playing") return;
    await fetchEngineLines();
    if (state.status !== "playing") return;
    const wantPers = els.arrowSourceSelect && els.arrowSourceSelect.value === "personality";
    const arrowCount = parseInt((els.arrowCountSelect && els.arrowCountSelect.value) || "1", 10) || 1;
    if (forceCalculate || els.autoAskToggle.checked || wantPers) {
      await requestEngineMove(true, forceCalculate || (wantPers && arrowCount > 1));
    }
  }

  function renderTelemetry(res, isPreview) {
    const movingSide = isPreview ? state.turn : state.turn === "w" ? "b" : "w";
    const sign = movingSide === "w" ? 1 : -1;
    let whiteGraphCp = state.whiteEvalCp;
    if (res.evalMate !== null && res.evalMate !== undefined) {
      const mSign = res.evalMate * sign;
      updateEvalVisuals(null, mSign);
      whiteGraphCp = mSign > 0 ? 600 : -600;
    } else if (res.evalCp !== null && res.evalCp !== undefined) {
      whiteGraphCp = res.evalCp * sign;
      updateEvalVisuals(whiteGraphCp, null);
    }
    state.evalHistory[state.moves.length] = whiteGraphCp;
    renderEvalGraph();

    state.sfBestMove = isPreview ? (res.stockfishBest || null) : null;
    state.hoverCandMove = null;
    state.rankedArrows = [];
    state.lastPvLines = res.pvLines || [];
    els.candidateBody.innerHTML = "";
    els.decisionModeBadge.className = "badge";

    const cands = res.candidates || [];
    const pvLines = res.pvLines || [];
    state.lastTelemetryCands = cands;

    if (isPreview && state.mode !== "play") {
      if (cands.length > 0) {
        const ordered = cands.slice().sort((a, b) => {
          if (a.selected && !b.selected) return -1;
          if (!a.selected && b.selected) return 1;
          return (b.finalScore || 0) - (a.finalScore || 0);
        });
        state.rankedArrows = ordered.slice(0, 5).map((c, idx) => ({
          rank: idx + 1,
          move: c.move,
          san: c.san || c.move,
        }));
      } else if (pvLines.length > 0) {
        state.rankedArrows = pvLines.slice(0, 5).map((p, idx) => ({
          rank: idx + 1,
          move: p.move,
          san: p.san || p.move,
        }));
      } else if (res.move) {
        state.rankedArrows = [{ rank: 1, move: res.move, san: res.moveSan || res.move }];
      }
    }

    const rankByMove = new Map();
    for (const item of state.rankedArrows) {
      rankByMove.set(item.move, item.rank);
    }

    const verb = isPreview ? "would play" : "played";
    const moveLabel = res.moveSan || res.move;
    if (res.bookHit) {
      els.decisionModeBadge.textContent = isPreview ? "Book Preview" : "Opening Book";
      els.decisionModeBadge.classList.add("book");
      els.decisionSummary.textContent = `HumanBook ${verb} ${moveLabel} (polyglot weight ${res.bookWeight}, biased for ${els.personalitySelect.value}).`;
      renderArrow();
      return;
    }

    const reranked = res.stockfishBest && res.move && res.stockfishBest !== res.move;
    els.decisionModeBadge.textContent = isPreview
      ? `Answer (${moveLabel})`
      : reranked
        ? "Reranked!"
        : `Depth ${res.depth}`;
    if (reranked || isPreview) els.decisionModeBadge.classList.add("reranked");

    if (cands.length > 0) {
      const sfBestCand = cands.find((x) => x.move === res.stockfishBest);
      const sfBestSan = (sfBestCand && sfBestCand.san) || res.stockfishBest;
      els.decisionSummary.textContent = reranked
        ? `Stockfish #1 was ${sfBestSan}, but ${els.personalitySelect.value} (${els.eloSlider.value}) ${verb} ${moveLabel} (score loss ${res.scoreLoss} cp).`
        : `${els.personalitySelect.value} (${els.eloSlider.value}) ${verb} ${moveLabel} at depth ${res.depth} (matched Stockfish #1).`;

      const maxAbsBonus = Math.max(25, ...cands.map((x) => Math.abs(x.humanBonus || 0)));
      for (const c of cands) {
        const bonus = c.humanBonus || 0;
        const pct = Math.min(100, Math.round((Math.abs(bonus) / maxAbsBonus) * 100));
        const signCls = bonus >= 0 ? "pos" : "neg";
        const bonusTxt = `${bonus >= 0 ? "+" : ""}${bonus}`;
        const rk = rankByMove.get(c.move);
        const rkBadge = rk ? `<span class="rank-pill r${rk}">${rk}</span>` : "";
        const tr = document.createElement("tr");
        if (c.selected) tr.className = "selected-row";
        tr.innerHTML = `
          <td>${rkBadge}${c.san || c.move}${c.selected ? " ★" : ""}</td>
          <td>${c.stockfishScore}</td>
          <td>${c.attack}</td>
          <td>${c.sacrifice}</td>
          <td>${c.initiative}</td>
          <td>${c.risk}</td>
          <td>
            <div class="bonus-cell">
              <span class="bonus-bar-track"><span class="bonus-bar-fill ${signCls}" style="width:${pct}%"></span></span>
              <span class="bonus-val ${signCls}">${bonusTxt}</span>
            </div>
          </td>
          <td>${c.finalScore}</td>
        `;
        tr.addEventListener("mouseenter", () => {
          if (state.mode === "play" && !state.suggestedMove) return;
          state.hoverCandMove = c.move;
          renderArrow();
        });
        tr.addEventListener("mouseleave", () => {
          state.hoverCandMove = null;
          renderArrow();
        });
        els.candidateBody.appendChild(tr);
      }
    } else if (pvLines.length > 0) {
      els.decisionSummary.textContent = `Pure Stockfish MultiPV (${pvLines.length} lines) at depth ${res.depth} — best ${moveLabel}.`;
      for (const line of pvLines) {
        const rk = rankByMove.get(line.move) || line.rank;
        const rkBadge = rk <= 5 ? `<span class="rank-pill r${rk}">${rk}</span>` : "";
        const scoreStr = line.scoreMate !== null && line.scoreMate !== undefined
          ? `M${line.scoreMate}`
          : String(line.scoreCp !== null && line.scoreCp !== undefined ? line.scoreCp : 0);
        const tr = document.createElement("tr");
        if (line.rank === 1) tr.className = "selected-row";
        tr.innerHTML = `
          <td>${rkBadge}${line.san || line.move}${line.rank === 1 ? " ★" : ""}</td>
          <td>${scoreStr}</td>
          <td>-</td>
          <td>-</td>
          <td>-</td>
          <td>-</td>
          <td>Pure SF</td>
          <td>${scoreStr}</td>
        `;
        tr.addEventListener("mouseenter", () => {
          if (state.mode === "play" && !state.suggestedMove) return;
          state.hoverCandMove = line.move;
          renderArrow();
        });
        tr.addEventListener("mouseleave", () => {
          state.hoverCandMove = null;
          renderArrow();
        });
        els.candidateBody.appendChild(tr);
      }
    } else {
      els.decisionSummary.textContent = `${verb} ${moveLabel} at depth ${res.depth}.`;
    }
    renderArrow();
  }

  async function requestEngineMove(preview = false, forceNoBook = false) {
    if (isViewingHistory()) {
      if (state.mode === "analysis") {
        state.moves = state.moves.slice(0, getCurrentPly());
      }
      state.viewPly = null;
      state.historyLegalMoves = null;
    }
    const reqGen = ++state.engineReqGen;
    const thinkStartAt = performance.now();
    state.busy = true;
    if (state.mode !== "play") {
      els.thinkingOverlay.classList.remove("hidden");
    }
    const engineSide = state.turn;
    const engineOnTop = (!state.flipped && engineSide === "b") || (state.flipped && engineSide === "w");
    const thinkingBar = !preview && state.mode === "play" ? (engineOnTop ? els.topPlayerBar : els.bottomPlayerBar) : null;
    if (thinkingBar) thinkingBar.classList.add("engine-thinking");

    const useClock = clockState.enabled && state.mode === "play" && !preview;
    const preEngineMs = engineSide === "w" ? clockState.wMs : clockState.bMs;
    if (useClock) {
      ensureClockRunning();
      clockState.pausedForEngine = false;
      clockState.lastTickAt = performance.now();
    }
    let didRender = false;
    try {
      const arrowCount = parseInt((els.arrowCountSelect && els.arrowCountSelect.value) || "1", 10) || 1;
      const wantMultiPv = preview && state.mode !== "play" ? arrowCount : 1;
      const wantPers = els.arrowSourceSelect && els.arrowSourceSelect.value === "personality";
      const useBook = forceNoBook || (preview && state.mode !== "play" && arrowCount > 1 && (state.mode === "free" || wantPers))
        ? false
        : els.bookToggle.checked;
      const payload = {
        fen: state.startFen,
        moves: state.moves,
        preview,
        humanStyle: els.humanStyleToggle.checked,
        personality: els.personalitySelect.value,
        elo: parseInt(els.eloSlider.value, 10),
        limitStrength: els.limitStrengthToggle.checked,
        openingBook: useBook,
        movetime: parseInt(els.movetimeSelect.value, 10),
        multiPv: wantMultiPv,
      };
      if (useClock) {
        payload.wtime = Math.max(100, Math.round(clockState.wMs));
        payload.btime = Math.max(100, Math.round(clockState.bMs));
        payload.winc = clockState.incMs;
        payload.binc = clockState.incMs;
      }
      const res = await postJson("/api/engine_move", payload);
      if (state.engineReqGen !== reqGen) return;

      // In Play vs Engine, give HumanFish a smooth 1.5s think pacing
      if (!preview && state.mode === "play") {
        const minThinkMs = useClock ? Math.min(1500, Math.max(250, preEngineMs - 800)) : 1500;
        const elapsedTotal = performance.now() - thinkStartAt;
        if (elapsedTotal < minThinkMs) {
          await new Promise((resolve) => setTimeout(resolve, minThinkMs - elapsedTotal));
          if (state.engineReqGen !== reqGen) return;
        }
      }

      if (useClock) {
        clockState.pausedForEngine = false;
        const spent = Math.max(res.elapsedMs || 0, Math.round(performance.now() - thinkStartAt));
        const remaining = preEngineMs - spent;
        if (remaining <= 0) {
          if (engineSide === "w") clockState.wMs = 0;
          else clockState.bMs = 0;
          handleTimeout(engineSide);
          return;
        }
        const updated = remaining + clockState.incMs;
        if (engineSide === "w") clockState.wMs = updated;
        else clockState.bMs = updated;
        clockState.lastTickAt = performance.now();
      }
      if (preview) {
        state.suggestedMove = res.move || null;
      } else {
        state.suggestedMove = null;
        state.sfBestMove = null;
        state.hoverCandMove = null;
        state.rankedArrows = [];
        let playBrilliantAudio = false;
        if (res.move) {
          queueSlideForUci(res.move, false);
          state.moves.push(res.move);
          state.lastMove = res.move;
          const toSq = res.move.slice(2, 4);
          const sel = (res.candidates || []).find((c) => c.selected || c.move === res.move);
          const isCheck = Boolean(res.state && res.state.lastMoveMeta && res.state.lastMoveMeta.isCheck);
          if (sel && sel.sacrifice >= 80 && sel.humanBonus >= 55) {
            state.lastBrilliantSq = toSq;
            playBrilliantAudio = res.state && res.state.status !== "checkmate";
          } else if (sel && sel.sacrifice >= 60) {
            state.lastSacrificeSq = toSq;
          } else if ((res.reranked && sel && sel.humanBonus >= 45) || isCheck) {
            state.lastGreatSq = toSq;
          }
        }
        state.lastMoveMeta = res.state ? res.state.lastMoveMeta : null;
        state.animateLastMoveFx = true;
        if (playBrilliantAudio) {
          playBrilliantChime();
        } else {
          playMoveSound(
            res.state ? res.state.lastMoveMeta : null,
            res.state ? res.state.status : null
          );
        }
      }
      applyState(res.state, preview);
      didRender = true;
      renderTelemetry(res, preview);
      if (!preview && state.status === "playing") ensureClockRunning();
    } finally {
      if (thinkingBar) thinkingBar.classList.remove("engine-thinking");
      clockState.pausedForEngine = false;
      state.busy = false;
      els.thinkingOverlay.classList.add("hidden");
      if (didRender) syncBoardInteractivity();
      else renderBoard();
      updateClockUI();
    }
  }

  function applyModeVisibility(mode) {
    const isReview = mode === "review";
    const reviewImportOpen = els.reviewImportBox && !els.reviewImportBox.classList.contains("hidden");
    const showEngineLines =
      mode === "analysis" ||
      mode === "free" ||
      (isReview && !reviewImportOpen && reviewState.activeTab === "analysis" && Boolean(reviewState.data));
    els.modePlayBtn.classList.toggle("active", mode === "play");
    els.modeAnalysisBtn.classList.toggle("active", mode === "analysis");
    els.modeFreeBtn.classList.toggle("active", mode === "free");
    els.modeReviewBtn.classList.toggle("active", isReview);
    els.autoAskLabel.classList.toggle("hidden", mode === "play" || isReview);
    els.engineLinesCard.classList.toggle("hidden", !showEngineLines);
    els.engineLinesCard.classList.toggle("review-compact-pv", isReview && reviewState.activeTab === "analysis");
    if (els.reviewTimelineCard) {
      els.reviewTimelineCard.classList.toggle(
        "hidden",
        !(isReview && !reviewImportOpen && reviewState.activeTab === "analysis" && Boolean(reviewState.data))
      );
    }
    if (isReview) syncReviewImportControls();
    if (els.engineLinesSelectors) els.engineLinesSelectors.classList.toggle("hidden", isReview);
    if (els.engineControlsCard) els.engineControlsCard.classList.toggle("hidden", isReview);
    if (els.decisionCard) els.decisionCard.classList.toggle("hidden", isReview);
    if (els.movesPgnCard) els.movesPgnCard.classList.toggle("hidden", isReview);
    if (els.gameActionBar) {
      for (const id of ["newGameWhiteBtn", "newGameBlackBtn", "resignBtn", "undoBtn", "editBoardBtn", "askPlayerBtn", "engineStepBtn"]) {
        const btn = document.getElementById(id);
        if (btn) btn.classList.toggle("hidden", isReview);
      }
    }
    els.freeBoardDock.classList.toggle("hidden", mode !== "free");
    els.freeBankTop.classList.toggle("hidden", mode !== "free");
    els.freeBankBottom.classList.toggle("hidden", mode !== "free");
    els.reviewPanel.classList.toggle("hidden", !isReview);
  }

  function setMode(mode) {
    if (state.busy) return;
    if (mode !== "review") {
      cancelCoachSpeech();
      stopCoachFollowUp(false);
    }
    state.mode = mode;
    applyModeVisibility(mode);

    if (mode === "play") {
      state.humanColor = state.turn;
      state.rankedArrows = [];
      state.enginePvArrows = [];
    } else if (mode === "free") {
      const dispFen = getDisplayedFen();
      freeState.board = parseBoard(dispFen);
      freeState.turn = dispFen.split(" ")[1] || state.turn;
      freeState.setupError = null;
      syncFreeTurnRadios();
      els.freeSetupHint.classList.add("hidden");
      renderFreeBanks();
    } else if (mode === "review" && reviewState.data) {
      applyReviewDatasetToBoard(reviewState.data, Math.min(getCurrentPly(), reviewState.data.uciMoves.length));
      return;
    }
    resetClocks();
    updateStatus();
    renderBoard();
    if ((mode === "analysis" || mode === "free") && state.status === "playing") {
      refreshAnalysisPanels(false);
    }
  }

  async function startNewGame(humanColor) {
    if (state.busy) return;
    state.humanColor = humanColor;
    state.flipped = humanColor === "b";
    state.startFen = null;
    state.moves = [];
    state.viewPly = null;
    state.historyLegalMoves = null;
    state.lastMove = null;
    state.suggestedMove = null;
    state.sfBestMove = null;
    state.hoverCandMove = null;
    state.evalHistory = [0];
    state.endReasonWinner = null;
    state.annotatedSquares.clear();
    state.userArrows = [];
    els.fenError.classList.add("hidden");
    els.freeSetupHint.classList.add("hidden");
    freeState.board = parseBoard(START_FEN);
    freeState.turn = "w";
    freeState.setupError = null;
    state.rankedArrows = [];
    state.enginePvArrows = [];
    els.engineLinesBody.innerHTML = "";
    els.engineLinesDepthBadge.textContent = "Depth -";
    syncFreeTurnRadios();
    if (state.mode === "free") renderFreeBanks();
    updateEvalVisuals(0, null);
    els.candidateBody.innerHTML = "";
    els.decisionModeBadge.className = "badge";
    els.decisionModeBadge.textContent = "New Game";
    els.decisionSummary.textContent =
      state.mode === "free"
        ? "Free Board: drag any piece anywhere in any order or ask HumanFish."
        : state.mode === "analysis"
          ? "Analysis mode: move both sides freely or ask the player."
          : "Game started.";
    resetClocks();
    const st = await postJson("/api/new_game", {});
    applyState(st);
    if (state.mode === "play" && humanColor === "b") {
      await requestEngineMove(false);
    } else if (state.mode === "analysis" || state.mode === "free") {
      await refreshAnalysisPanels(false);
    }
  }

  async function applyPositionFen(fen, switchToAnalysis = false) {
    els.fenError.classList.add("hidden");
    try {
      const st = await postJson("/api/state", { fen, moves: [] });
      state.startFen = st.fen;
      state.moves = [];
      state.viewPly = null;
      state.historyLegalMoves = null;
      state.lastMove = null;
      state.suggestedMove = null;
      state.sfBestMove = null;
      state.hoverCandMove = null;
      state.evalHistory = [0];
      state.endReasonWinner = null;
      state.annotatedSquares.clear();
      state.userArrows = [];
      if (switchToAnalysis && state.mode !== "free") {
        state.mode = "analysis";
        applyModeVisibility("analysis");
      } else if (state.mode === "play") {
        state.humanColor = st.turn;
      }
      resetClocks();
      updateEvalVisuals(0, null);
      applyState(st);
      if ((state.mode === "analysis" || state.mode === "free") && st.status === "playing") {
        await refreshAnalysisPanels(false);
      }
      return true;
    } catch (err) {
      els.fenError.textContent = err.message;
      els.fenError.classList.remove("hidden");
      return false;
    }
  }

  // Board Editor helpers
  function renderEditorPalette() {
    const tools = [
      "K", "Q", "R", "B", "N", "P", "ERASE",
      "k", "q", "r", "b", "n", "p",
    ];
    els.editorPalette.innerHTML = "";
    for (const tool of tools) {
      const btn = document.createElement("button");
      btn.className = "pal-btn" + (editorState.selectedTool === tool ? " active" : "");
      btn.innerHTML = tool === "ERASE" ? "Erase" : PIECE_SVGS[tool];
      btn.title = tool === "ERASE" ? "Clear square" : `Place ${tool}`;
      btn.addEventListener("click", () => {
        editorState.selectedTool = tool;
        renderEditorPalette();
      });
      els.editorPalette.appendChild(btn);
    }
  }

  function renderEditorBoard() {
    els.editorBoard.innerHTML = "";
    for (let rIdx = 0; rIdx < 8; rIdx++) {
      const rank = state.flipped ? rIdx : 7 - rIdx;
      for (let fIdx = 0; fIdx < 8; fIdx++) {
        const file = state.flipped ? 7 - fIdx : fIdx;
        const isLight = (file + rank) % 2 === 1;
        const sqEl = document.createElement("div");
        sqEl.className = `square ${isLight ? "light" : "dark"}`;
        const piece = editorState.board[rank][file];
        if (piece) {
          const pieceEl = document.createElement("div");
          pieceEl.className = "piece";
          pieceEl.innerHTML = PIECE_SVGS[piece];
          sqEl.appendChild(pieceEl);
        }
        sqEl.addEventListener("click", () => {
          if (editorState.selectedTool === "ERASE") {
            editorState.board[rank][file] = null;
          } else {
            editorState.board[rank][file] =
              editorState.board[rank][file] === editorState.selectedTool ? null : editorState.selectedTool;
          }
          renderEditorBoard();
        });
        els.editorBoard.appendChild(sqEl);
      }
    }
  }

  function openEditor() {
    if (state.busy) return;
    editorState.board = parseBoard(state.fen);
    const parts = state.fen.split(" ");
    els.editorTurnSelect.value = parts[1] || "w";
    const castling = parts[2] || "-";
    els.castleWK.checked = castling.includes("K");
    els.castleWQ.checked = castling.includes("Q");
    els.castleBK.checked = castling.includes("k");
    els.castleBQ.checked = castling.includes("q");
    els.editorError.classList.add("hidden");
    renderEditorPalette();
    renderEditorBoard();
    els.editorModal.classList.remove("hidden");
  }

  els.modePlayBtn.addEventListener("click", () => setMode("play"));
  els.modeAnalysisBtn.addEventListener("click", () => setMode("analysis"));
  els.modeFreeBtn.addEventListener("click", () => setMode("free"));
  els.modeReviewBtn.addEventListener("click", () => setMode("review"));

  function applyReviewDatasetToBoard(data, targetPly = 0) {
    state.startFen = data.startFen;
    state.moves = listCopy(data.uciMoves || []);
    state.sanMoves = listCopy(data.sanMoves || []);
    state.fenHistory = listCopy(data.fenHistory || [START_FEN]);
    state.evalHistory = listCopy(data.evalHistory || [0]);
    state.fen = state.fenHistory[state.fenHistory.length - 1] || START_FEN;
    state.turn = state.fen.split(" ")[1] || "w";
    state.status = "playing";
    state.legalMoves = [];
    state.historyLegalMoves = null;
    state.suggestedMove = null;
    state.sfBestMove = null;
    state.hoverCandMove = null;
    state.rankedArrows = [];
    state.enginePvArrows = [];
    state.annotatedSquares.clear();
    state.userArrows = [];
    reviewState.branch = null;
    reviewState.branchGen++;
    state.viewPly = Math.max(0, Math.min(state.moves.length, targetPly));
    resetClocks();
    updateStatus();
    updateReviewPlyPanel();
    renderBoard();
    ensureReviewLegalMoves(state.viewPly);
  }

  function listCopy(arr) {
    return Array.isArray(arr) ? arr.slice() : [];
  }

  function renderReviewReportCard(data) {
    const h = data.headers || {};
    const rc = data.reportCard || {};
    const w = rc.white || { accuracy: 0, acpl: 0, counts: {}, phases: {} };
    const b = rc.black || { accuracy: 0, acpl: 0, counts: {}, phases: {} };

    els.reviewMatchTitle.textContent = `${h.white || "White"}${h.whiteElo ? ` (${h.whiteElo})` : ""} vs ${h.black || "Black"}${h.blackElo ? ` (${h.blackElo})` : ""}`;
    const metaParts = [h.result || "*", h.opening || h.eco || "", h.timeControl || "", `Depth ${data.depth} · ${(data.elapsedMs / 1000).toFixed(1)}s`].filter(Boolean);
    els.reviewMatchMeta.textContent = metaParts.join(" · ");

    const wAccVal = Number(w.accuracy || 0);
    const bAccVal = Number(b.accuracy || 0);
    els.reviewWhiteLabel.textContent = h.white || "White";
    els.reviewBlackLabel.textContent = h.black || "Black";
    els.reviewWhiteAcc.textContent = wAccVal.toFixed(1);
    els.reviewBlackAcc.textContent = bAccVal.toFixed(1);
    els.reviewWhiteAcpl.textContent = `ACPL ${Number(w.acpl || 0).toFixed(1)}`;
    els.reviewBlackAcpl.textContent = `ACPL ${Number(b.acpl || 0).toFixed(1)}`;

    els.reviewWhiteGameElo.textContent = w.estimatedElo ? String(w.estimatedElo) : "--";
    els.reviewBlackGameElo.textContent = b.estimatedElo ? String(b.estimatedElo) : "--";

    const wp = w.phases || {};
    const bp = b.phases || {};
    const phaseCellHtml = (val) => {
      if (val === null || val === undefined) {
        return `<span class="phase-stat-num none">–</span>`;
      }
      const num = Number(val);
      const cls = num >= 85 ? "high" : num >= 70 ? "mid" : "low";
      return `<span class="phase-stat-num ${cls}">${num.toFixed(0)}%</span>`;
    };
    const phaseRows = [
      { key: "opening", label: "Opening", icon: "🌅" },
      { key: "middlegame", label: "Middlegame", icon: "⚔️" },
      { key: "endgame", label: "Endgame", icon: "👑" },
    ];
    els.reviewPhaseTableBody.innerHTML = "";
    for (const row of phaseRows) {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td class="phase-label-cell">${row.label}</td>
        <td>${phaseCellHtml(wp[row.key])}</td>
        <td class="col-icon"><span class="phase-icon-badge">${row.icon}</span></td>
        <td>${phaseCellHtml(bp[row.key])}</td>
      `;
      els.reviewPhaseTableBody.appendChild(tr);
    }

    els.reviewClassTableBody.innerHTML = "";
    for (const cls of REVIEW_CLASSES) {
      const wc = (w.counts && w.counts[cls.key]) || 0;
      const bc = (b.counts && b.counts[cls.key]) || 0;
      const tr = document.createElement("tr");
      tr.className = "review-class-row";
      tr.title = `Click to jump to next ${cls.label} move`;
      tr.innerHTML = `
        <td><span class="cls-txt-${cls.key}" style="font-weight:700;">${cls.label}</span></td>
        <td><span class="review-class-count cls-txt-${cls.key}">${wc}</span></td>
        <td class="col-icon"><span class="cls-pill cls-${cls.key}">${cls.badge}</span></td>
        <td><span class="review-class-count cls-txt-${cls.key}">${bc}</span></td>
      `;
      tr.addEventListener("click", () => {
        if (wc + bc > 0) jumpToClass(cls.key);
      });
      els.reviewClassTableBody.appendChild(tr);
    }

    const cs = rc.coachSummary || {};
    if (els.coachSummaryHeadline) {
      els.coachSummaryHeadline.textContent = cs.headline || "GothamChess Coach Review Ready";
    }
    if (els.coachSummaryBody) {
      els.coachSummaryBody.textContent = (cs.bullets && cs.bullets.join(" ")) || "Inspect your Report Card or switch to Review Analysis for move-by-move coaching.";
    }

    els.reviewReportCard.classList.remove("hidden");
    els.reviewImportBox.classList.add("hidden");
    els.reviewToggleImportBtn.classList.remove("hidden");
    els.reviewToggleImportBtn.textContent = "New PGN";
    syncReviewImportControls();
    els.reviewStatusBadge.className = "badge book";
    els.reviewStatusBadge.textContent = `${data.moves.length} Plies Analyzed`;
    setReviewTab("report", false);
  }

  function formatCoachSpeechText(raw) {
    return String(raw || "")
      .replace(/\bO-O-O\b/g, "castles queenside")
      .replace(/\bO-O\b/g, "castles kingside")
      .replace(/(\d+)\.\.\./g, "move $1, ")
      .replace(/(\d+)\./g, "move $1, ")
      .replace(/\b([NBRQK])([a-h1-8]*x?)([a-h][1-8])/g, (_, pc, mid, sq) => {
        const names = { N: "Knight", B: "Bishop", R: "Rook", Q: "Queen", K: "King" };
        const act = mid.includes("x") ? "takes" : "to";
        return `${names[pc] || pc} ${act} ${sq}`;
      })
      .replace(/#/g, " checkmate")
      .replace(/\+/g, " check")
      .replace(/!!/g, " brilliant move ")
      .replace(/\?\?/g, " blunder ")
      .replace(/\?!/g, " inaccuracy ");
  }

  function cancelCoachSpeech() {
    ++reviewState.coachSpeechGen;
    if (els.coachAvatarWrap) els.coachAvatarWrap.classList.remove("speaking");
    if (reviewState.coachAudio) {
      try {
        reviewState.coachAudio.pause();
        reviewState.coachAudio.src = "";
      } catch (_) {}
      reviewState.coachAudio = null;
    }
    try {
      if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
      }
    } catch (_) {}
  }

  function speakCoach(bodyText, force = false) {
    cancelCoachSpeech();
    if (!force && (!reviewState.coachVoiceEnabled || !state.soundEnabled)) return;
    const raw = String(bodyText || "").trim();
    if (!raw) return;
    const gen = reviewState.coachSpeechGen;
    const spoken = formatCoachSpeechText(raw).slice(0, 580);
    const url = `/api/tts?text=${encodeURIComponent(spoken)}`;
    try {
      const audio = new Audio(url);
      audio.volume = 1.0;
      reviewState.coachAudio = audio;
      audio.onplay = () => {
        if (reviewState.coachSpeechGen === gen && els.coachAvatarWrap) {
          els.coachAvatarWrap.classList.add("speaking");
        }
      };
      audio.onended = () => {
        if (reviewState.coachSpeechGen === gen) {
          if (els.coachAvatarWrap) els.coachAvatarWrap.classList.remove("speaking");
          reviewState.coachAudio = null;
        }
      };
      audio.onerror = () => {
        if (reviewState.coachSpeechGen === gen && els.coachAvatarWrap) {
          els.coachAvatarWrap.classList.remove("speaking");
        }
      };
      const p = audio.play();
      if (p && typeof p.catch === "function") {
        p.catch(() => {
          if (reviewState.coachSpeechGen === gen && els.coachAvatarWrap) {
            els.coachAvatarWrap.classList.remove("speaking");
          }
        });
      }
    } catch (_) {}
  }

  function stopCoachFollowUp(redraw = true) {
    ++reviewState.followUpGen;
    if (reviewState.followUpTimer) {
      clearTimeout(reviewState.followUpTimer);
      reviewState.followUpTimer = null;
    }
    const hadBoard = Boolean(reviewState.followUpBoard);
    reviewState.followUpBoard = null;
    if (els.coachResetLineBtn) els.coachResetLineBtn.classList.add("hidden");
    if (els.coachShowLineBtn) els.coachShowLineBtn.disabled = false;
    if (redraw && hadBoard) {
      renderBoard();
    }
  }

  async function playCoachFollowUp() {
    if (state.mode !== "review" || !reviewState.data) return;
    const ply = getCurrentPly();
    const moves = reviewState.data.moves || [];
    const mv = ply > 0 ? moves[ply - 1] : null;
    const pv = mv && mv.topLines && mv.topLines[0] ? mv.topLines[0].pv || [] : [];
    if (!mv || pv.length === 0) return;

    stopCoachFollowUp(false);
    const gen = ++reviewState.followUpGen;
    if (els.coachShowLineBtn) els.coachShowLineBtn.disabled = true;
    if (els.coachResetLineBtn) els.coachResetLineBtn.classList.remove("hidden");

    const seq = pv.slice(0, 3);
    const prefix = [];
    for (let i = 0; i < seq.length; i++) {
      if (reviewState.followUpGen !== gen || state.mode !== "review") return;
      prefix.push(seq[i]);
      try {
        const st = await postJson("/api/state", { fen: mv.fenBefore, moves: prefix });
        if (reviewState.followUpGen !== gen || state.mode !== "review") return;
        queueSlideForUci(seq[i], false);
        reviewState.followUpBoard = {
          fen: st.fen,
          lastMove: seq[i],
          status: st.status,
          incheck: st.incheck,
        };
        playMoveSound(st.lastMoveMeta, st.status);
        renderBoard();
      } catch (_) {
        break;
      }
      if (i + 1 < seq.length) {
        await new Promise((r) => {
          reviewState.followUpTimer = setTimeout(r, 700);
        });
      }
    }
    if (reviewState.followUpGen === gen && els.coachShowLineBtn) {
      els.coachShowLineBtn.disabled = false;
    }
  }

  function setReviewTab(tabName, speakNow = true) {
    reviewState.activeTab = tabName === "analysis" ? "analysis" : "report";
    const isAnalysis = reviewState.activeTab === "analysis";
    if (els.reviewTabReportBtn) els.reviewTabReportBtn.classList.toggle("active", !isAnalysis);
    if (els.reviewTabAnalysisBtn) els.reviewTabAnalysisBtn.classList.toggle("active", isAnalysis);
    if (els.reviewReportTabPane) els.reviewReportTabPane.classList.toggle("hidden", isAnalysis);
    if (els.reviewAnalysisTabPane) els.reviewAnalysisTabPane.classList.toggle("hidden", !isAnalysis);

    if (state.mode === "review") {
      applyModeVisibility("review");
      if (!isAnalysis) {
        cancelCoachSpeech();
        stopCoachFollowUp(true);
      } else {
        updateReviewPlyPanel(speakNow);
      }
    }
  }

  function updateReviewPlyPanel(allowSpeak = true) {
    if (state.mode !== "review" || !reviewState.data) return;
    if (reviewState.branch && reviewState.branch.cursor > 0) {
      updateReviewBranchPanel();
      return;
    }
    const ply = getCurrentPly();
    const moves = reviewState.data.moves || [];
    els.engineLinesDepthBadge.textContent = `Depth ${reviewState.data.depth || "-"}`;

    if (ply === 0 || !moves[ply - 1]) {
      const firstLines = moves[0] ? moves[0].topLines || [] : [];
      const firstTurn = moves[0] ? moves[0].turnBefore : "w";
      const firstFen = moves[0] ? moves[0].fenBefore : state.startFen;
      updateEvalVisuals(moves[0] ? moves[0].evalBeforeCp : 0, moves[0] ? moves[0].evalBeforeMate : null);
      renderReviewEngineLinesTable(firstLines, firstTurn, firstFen, 1);
      els.reviewMoveCallout.className = "review-callout";
      els.reviewCalloutEmblem.textContent = "★";
      els.reviewCalloutText.textContent = "Starting position · Press > or Next Key Move to review the game.";
      if (els.coachTopicBadge) els.coachTopicBadge.textContent = "Intro";
      if (els.coachEvalPill) els.coachEvalPill.textContent = "0.00";
      if (els.coachHeadline) els.coachHeadline.textContent = "Starting position";
      if (els.coachBody) els.coachBody.textContent = "Step forward or hit Next Key to hear GothamChess review the game.";
      if (els.coachShowLineBtn) els.coachShowLineBtn.classList.add("hidden");
      return;
    }

    const mv = moves[ply - 1];
    if (mv.evalAfterMate !== null && mv.evalAfterMate !== undefined) {
      const mSign = mv.evalAfterMate * (mv.turnAfter === "w" ? 1 : -1);
      updateEvalVisuals(null, mSign);
    } else {
      const wCp = (mv.evalAfterCp || 0) * (mv.turnAfter === "w" ? 1 : -1);
      updateEvalVisuals(wCp, null);
    }

    renderReviewEngineLinesTable(mv.topLines || [], mv.turnBefore, mv.fenBefore, mv.moveNumber);

    const meta = REVIEW_CLASS_MAP[mv.classification] || { badge: "", label: mv.classification };
    const prefix = mv.turn === "w" ? `${mv.moveNumber}.` : `${mv.moveNumber}...`;
    const evalText = formatEvalWhite(mv.evalAfterCp, mv.evalAfterMate, mv.turnAfter).text;
    let detail = `${prefix}${mv.san} is ${meta.label} (${evalText})`;
    const noBestClasses = new Set(["book", "brilliant", "great", "best"]);
    if (mv.bestSan && mv.bestMove !== mv.uci && !noBestClasses.has(mv.classification)) {
      detail += ` · Best was ${prefix}${mv.bestSan}${mv.winDrop > 0 ? ` (-${mv.winDrop}% win)` : ""}`;
    } else if (mv.clk) {
      detail += ` · Clock ${mv.clk}`;
    }
    els.reviewMoveCallout.className = `review-callout cls-${mv.classification} hidden`;
    els.reviewCalloutEmblem.className = `callout-emblem small-emblem cls-${mv.classification}`;
    els.reviewCalloutEmblem.textContent = meta.badge || "★";
    els.reviewCalloutText.textContent = detail;

    const coach = mv.coach || {
      tag: meta.label,
      headline: detail,
      body: "Inspect the Top Engine Moves table below to compare continuations.",
    };
    if (els.coachTopicBadge) els.coachTopicBadge.textContent = coach.tag || "Coach";
    if (els.coachEvalPill) els.coachEvalPill.textContent = evalText;
    if (els.coachHeadline) {
      els.coachHeadline.textContent = `${prefix}${mv.san} is ${meta.label}`;
    }
    if (els.coachBody) els.coachBody.textContent = coach.body || "";

    const hasFollowUp =
      mv.topLines &&
      mv.topLines[0] &&
      (mv.topLines[0].pv || []).length > 0 &&
      (mv.bestMove !== mv.uci || mv.classification === "brilliant" || mv.classification === "great");
    if (els.coachShowLineBtn) {
      els.coachShowLineBtn.classList.toggle("hidden", !hasFollowUp);
    }

    if (allowSpeak && reviewState.activeTab === "analysis") {
      speakCoach(coach.body || coach.headline);
    }
  }

  function jumpToClass(clsKey) {
    if (!reviewState.data || !reviewState.data.moves || state.busy) return;
    setReviewTab("analysis", false);
    const moves = reviewState.data.moves;
    const cur = getCurrentPly();
    for (let i = cur; i < moves.length; i++) {
      if (moves[i].classification === clsKey) {
        jumpToPly(moves[i].ply);
        return;
      }
    }
    for (let i = 0; i < Math.min(cur, moves.length); i++) {
      if (moves[i].classification === clsKey) {
        jumpToPly(moves[i].ply);
        return;
      }
    }
  }

  function renderReviewEngineLinesTable(lines, turnForEval, startFen = null, fallbackMoveNum = 1) {
    els.engineLinesBody.innerHTML = "";
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      const rank = line.rank || i + 1;
      const ev = formatEvalWhite(line.scoreCp, line.scoreMate, turnForEval);
      const pvStr = (line.pvSan && line.pvSan.length ? line.pvSan : line.pv || []).join(" ");
      const pvHtml = formatPvContinuationHtml(line, startFen, fallbackMoveNum, turnForEval);
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td><span class="rank-pill r${Math.min(5, rank)}">${rank}</span></td>
        <td><span class="pv-eval ${ev.pos ? "pos" : "neg"}">${ev.text}</span></td>
        <td class="pv-cont" title="${escapeHtml(pvStr)}">${pvHtml}</td>
      `;
      tr.addEventListener("mouseenter", () => {
        state.hoverCandMove = line.move;
        renderArrow();
      });
      tr.addEventListener("mouseleave", () => {
        state.hoverCandMove = null;
        renderArrow();
      });
      els.engineLinesBody.appendChild(tr);
    }
  }

  function jumpToMistake(direction) {
    if (!reviewState.data || !reviewState.data.moves || state.busy) return;
    const moves = reviewState.data.moves;
    const cur = getCurrentPly();
    const bad = new Set(["inaccuracy", "mistake", "blunder", "brilliant", "great"]);
    if (direction > 0) {
      for (let i = cur; i < moves.length; i++) {
        if (bad.has(moves[i].classification)) {
          jumpToPly(moves[i].ply);
          return;
        }
      }
    } else {
      for (let i = Math.min(moves.length - 1, cur - 2); i >= 0; i--) {
        if (bad.has(moves[i].classification)) {
          jumpToPly(moves[i].ply);
          return;
        }
      }
    }
  }

  async function runPgnReview() {
    if (state.busy) return;
    const pgn = (els.pgnReviewInput.value || "").trim();
    if (!pgn) {
      els.reviewError.textContent = "Paste a PGN or select a Chess.com game first.";
      els.reviewError.classList.remove("hidden");
      return;
    }
    els.reviewError.classList.add("hidden");
    state.busy = true;
    els.analyzePgnBtn.disabled = true;
    els.reviewStatusBadge.className = "badge reranked";
    els.reviewStatusBadge.textContent = "Analyzing...";
    els.thinkingOverlay.classList.remove("hidden");
    try {
      const depth = parseInt(els.reviewDepthSelect.value || "12", 10) || 12;
      const data = await postJson("/api/review_pgn", { pgn, depth, multiPv: 3 });
      reviewState.data = data;
      reviewState.branch = null;
      reviewState.legalCache = {};
      reviewState.branchGen++;
      renderReviewReportCard(data);
      const firstKey = (data.moves || []).find((m) => ["mistake", "blunder", "brilliant"].includes(m.classification));
      applyReviewDatasetToBoard(data, firstKey ? firstKey.ply : Math.min(1, data.uciMoves.length));
    } catch (err) {
      els.reviewError.textContent = err.message || "Failed to analyze PGN.";
      els.reviewError.classList.remove("hidden");
      els.reviewStatusBadge.className = "badge";
      els.reviewStatusBadge.textContent = "Error";
    } finally {
      state.busy = false;
      els.analyzePgnBtn.disabled = false;
      els.thinkingOverlay.classList.add("hidden");
    }
  }

  function syncReviewImportControls() {
    const hasGames = Array.isArray(reviewState.chesscomGames) && reviewState.chesscomGames.length > 0;
    const hasReport = Boolean(reviewState.data);
    const importOpen = !els.reviewImportBox.classList.contains("hidden");
    if (els.reviewBackToGamesBtn) {
      els.reviewBackToGamesBtn.classList.toggle("hidden", !hasGames || importOpen);
      if (hasGames) {
        els.reviewBackToGamesBtn.textContent = `← Games (${reviewState.chesscomGames.length})`;
      }
    }
    if (els.chesscomReturnReviewBtn) {
      els.chesscomReturnReviewBtn.classList.toggle("hidden", !hasReport || !importOpen);
    }
    if (els.reviewToggleImportBtn && hasReport) {
      els.reviewToggleImportBtn.textContent = importOpen ? "Hide Import" : "New PGN";
    }
  }

  function showChesscomGamesBrowser() {
    cancelCoachSpeech();
    stopCoachFollowUp(false);
    els.reviewImportBox.classList.remove("hidden");
    els.reviewReportCard.classList.add("hidden");
    els.engineLinesCard.classList.add("hidden");
    if (els.reviewTimelineCard) els.reviewTimelineCard.classList.add("hidden");
    if (reviewState.chesscomGames.length > 0 && els.chesscomGamesWrap) {
      els.chesscomGamesWrap.classList.remove("hidden");
      renderChesscomGamesList();
    }
    syncReviewImportControls();
  }

  function returnToAnalyzedReview() {
    if (!reviewState.data) return;
    els.reviewImportBox.classList.add("hidden");
    els.reviewReportCard.classList.remove("hidden");
    syncReviewImportControls();
    setReviewTab(reviewState.activeTab || "report", false);
  }

  function classifyChesscomGameOutcome(g, searchedLower) {
    const wLower = String(g.white || "").toLowerCase();
    const bLower = String(g.black || "").toLowerCase();
    const drawCodes = new Set(["agreed", "stalemate", "insufficient", "repetition", "50move", "timevsinsufficient"]);
    if (searchedLower && (wLower === searchedLower || bLower === searchedLower)) {
      const targetRes = wLower === searchedLower ? String(g.whiteResult || "") : String(g.blackResult || "");
      if (targetRes === "win") return { code: "win", badge: "W", cardCls: "outcome-win", detail: "Won" };
      if (drawCodes.has(targetRes)) return { code: "draw", badge: "½", cardCls: "outcome-draw", detail: targetRes || "Draw" };
      return { code: "loss", badge: "L", cardCls: "outcome-loss", detail: targetRes || "Lost" };
    }
    if (g.whiteResult === "win") return { code: "win", badge: "1-0", cardCls: "outcome-win", detail: "White won" };
    if (g.blackResult === "win") return { code: "loss", badge: "0-1", cardCls: "outcome-loss", detail: "Black won" };
    return { code: "draw", badge: "½", cardCls: "outcome-draw", detail: "Draw" };
  }

  function formatTimeControlLabel(tcRaw, tcClass) {
    const s = String(tcRaw || "").trim();
    const m = s.match(/^(\d+)(?:\+(\d+))?$/);
    if (m) {
      const baseMin = Math.round(parseInt(m[1], 10) / 60);
      const inc = m[2] ? `+${m[2]}` : "";
      return `${baseMin >= 1 ? `${baseMin}m` : `${m[1]}s`}${inc}`;
    }
    return tcClass || "chess";
  }

  function renderChesscomGamesList() {
    const games = reviewState.chesscomGames || [];
    if (!els.chesscomGamesWrap || !els.chesscomGamesList) return;
    els.chesscomGamesList.innerHTML = "";
    if (games.length === 0) {
      els.chesscomGamesWrap.classList.add("hidden");
      syncReviewImportControls();
      return;
    }

    const searchedLower = String(reviewState.chesscomUsername || "").trim().toLowerCase();
    if (els.chesscomGamesTitle) {
      const handle = reviewState.chesscomUsername || "Player";
      els.chesscomGamesTitle.textContent = `♟ ${handle} · ${games.length} Recent Games`;
    }

    const tcIcons = { blitz: "⚡", bullet: "🚀", rapid: "⏱", daily: "☀" };
    games.forEach((g, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      const out = classifyChesscomGameOutcome(g, searchedLower);
      const isSelected = reviewState.selectedChesscomGameIdx === idx;
      btn.className = `review-game-item ${out.cardCls}${isSelected ? " active-game" : ""}`;

      const dt = g.endTime
        ? new Date(g.endTime * 1000).toLocaleDateString(undefined, { month: "short", day: "numeric" })
        : "";
      const tcKey = String(g.timeClass || "blitz").toLowerCase();
      const tcIcon = tcIcons[tcKey] || "♟";
      const tcLabel = formatTimeControlLabel(g.timeControl, g.timeClass);
      const wIsTarget = searchedLower && String(g.white || "").toLowerCase() === searchedLower;
      const bIsTarget = searchedLower && String(g.black || "").toLowerCase() === searchedLower;

      btn.innerHTML = `
        <div class="game-card-top">
          <span class="game-res-badge ${out.code}">${out.badge}</span>
          <div class="game-players-line">
            <span class="game-player-chip${wIsTarget ? " searched-user" : ""}">♔ ${escapeHtml(g.white)} <span class="game-elo-tag">${escapeHtml(g.whiteElo)}</span></span>
            <span class="game-vs-sep">vs</span>
            <span class="game-player-chip${bIsTarget ? " searched-user" : ""}">♚ ${escapeHtml(g.black)} <span class="game-elo-tag">${escapeHtml(g.blackElo)}</span></span>
          </div>
        </div>
        <div class="game-card-bottom">
          <div class="game-meta-badges">
            <span class="tc-pill tc-${escapeHtml(tcKey)}">${tcIcon} ${escapeHtml(g.timeClass || "chess")} · ${escapeHtml(tcLabel)}</span>
            <span>${escapeHtml(out.detail)}${dt ? ` · ${escapeHtml(dt)}` : ""}</span>
          </div>
          <span class="game-analyze-cta">${isSelected ? "✓ Viewing" : "Analyze →"}</span>
        </div>
      `;
      btn.addEventListener("click", () => {
        reviewState.selectedChesscomGameIdx = idx;
        els.pgnReviewInput.value = g.pgn;
        renderChesscomGamesList();
        runPgnReview();
      });
      els.chesscomGamesList.appendChild(btn);
    });
    els.chesscomGamesWrap.classList.remove("hidden");
    syncReviewImportControls();
  }

  async function fetchChesscomGamesList() {
    const username = (els.chesscomUserInput.value || "").trim();
    if (!username) {
      els.reviewError.textContent = "Enter a Chess.com username first.";
      els.reviewError.classList.remove("hidden");
      return;
    }
    els.reviewError.classList.add("hidden");
    els.chesscomFetchBtn.disabled = true;
    els.chesscomFetchBtn.textContent = "Fetching...";
    try {
      const res = await postJson("/api/fetch_chesscom_games", { username, limit: 25 });
      const games = res.games || [];
      reviewState.chesscomGames = games;
      reviewState.chesscomUsername = res.username || username;
      reviewState.selectedChesscomGameIdx = null;
      if (games.length === 0) {
        if (els.chesscomGamesWrap) els.chesscomGamesWrap.classList.add("hidden");
        els.chesscomGamesList.innerHTML = "";
        els.reviewError.textContent = `No recent standard games found for '${username}'.`;
        els.reviewError.classList.remove("hidden");
        syncReviewImportControls();
        return;
      }
      renderChesscomGamesList();
    } catch (err) {
      els.reviewError.textContent = err.message || "Could not fetch Chess.com games.";
      els.reviewError.classList.remove("hidden");
    } finally {
      els.chesscomFetchBtn.disabled = false;
      els.chesscomFetchBtn.textContent = "Fetch Games";
    }
  }

  els.analyzePgnBtn.addEventListener("click", runPgnReview);
  els.chesscomFetchBtn.addEventListener("click", fetchChesscomGamesList);
  els.chesscomUserInput.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter") {
      ev.preventDefault();
      fetchChesscomGamesList();
    }
  });
  els.pgnReviewInput.addEventListener("input", () => {
    reviewState.selectedChesscomGameIdx = null;
  });
  els.reviewBackToGamesBtn.addEventListener("click", showChesscomGamesBrowser);
  els.chesscomReturnReviewBtn.addEventListener("click", returnToAnalyzedReview);
  els.uploadPgnBtn.addEventListener("click", () => els.pgnFileInput.click());
  els.pgnFileInput.addEventListener("change", async (ev) => {
    const file = ev.target.files && ev.target.files[0];
    if (!file) return;
    reviewState.selectedChesscomGameIdx = null;
    els.pgnReviewInput.value = await file.text();
    ev.target.value = "";
  });
  els.reviewToggleImportBtn.addEventListener("click", () => {
    const hiding = !els.reviewImportBox.classList.contains("hidden");
    if (hiding) {
      returnToAnalyzedReview();
    } else {
      showChesscomGamesBrowser();
    }
  });
  els.reviewPrevMistakeBtn.addEventListener("click", () => jumpToMistake(-1));
  els.reviewNextMistakeBtn.addEventListener("click", () => jumpToMistake(1));
  els.reviewTabReportBtn.addEventListener("click", () => setReviewTab("report", false));
  els.reviewTabAnalysisBtn.addEventListener("click", () => setReviewTab("analysis", true));
  els.startCoachReviewBtn.addEventListener("click", () => {
    setReviewTab("analysis", true);
    if (reviewState.data && reviewState.data.moves) {
      const firstKey = reviewState.data.moves.find((m) => ["mistake", "blunder", "brilliant"].includes(m.classification));
      if (firstKey && getCurrentPly() !== firstKey.ply) {
        jumpToPly(firstKey.ply);
      }
    }
  });
  els.coachVoiceToggleBtn.addEventListener("click", () => {
    reviewState.coachVoiceEnabled = !reviewState.coachVoiceEnabled;
    els.coachVoiceToggleBtn.classList.toggle("active", reviewState.coachVoiceEnabled);
    els.coachVoiceToggleBtn.textContent = reviewState.coachVoiceEnabled ? "🔊" : "🔇";
    if (!reviewState.coachVoiceEnabled) {
      cancelCoachSpeech();
    } else if (reviewState.activeTab === "analysis") {
      speakCoach(els.coachBody.textContent, true);
    }
  });
  els.coachReplayVoiceBtn.addEventListener("click", () => {
    speakCoach(els.coachBody.textContent, true);
  });
  els.coachShowLineBtn.addEventListener("click", playCoachFollowUp);
  els.coachResetLineBtn.addEventListener("click", () => {
    if (reviewState.branch) {
      const br = reviewState.branch;
      const slideUci = br.cursor > 0 ? br.moves[br.cursor - 1] : null;
      restoreFromReviewBranch(br.branchPly, slideUci, false);
    } else {
      stopCoachFollowUp(true);
    }
  });
  els.reviewNavStartBtn.addEventListener("click", () => jumpToPly(0));
  els.reviewNavPrevBtn.addEventListener("click", () => stepHistory(-1));
  els.reviewNavNextBtn.addEventListener("click", () => stepHistory(1));
  els.reviewNavEndBtn.addEventListener("click", () => jumpToPly(state.moves.length));
  els.reviewGraphWrap.addEventListener("click", (ev) => {
    if (state.busy || state.moves.length === 0) return;
    const rect = els.reviewGraphWrap.getBoundingClientRect();
    const frac = Math.max(0, Math.min(1, (ev.clientX - rect.left) / Math.max(1, rect.width)));
    jumpToPly(Math.round(frac * state.moves.length));
  });
  els.reviewPracticeBtn.addEventListener("click", async () => {
    if (state.busy) return;
    const fen = getDisplayedFen();
    await applyPositionFen(fen, true);
  });

  els.freeTurnWhite.addEventListener("change", () => {
    if (state.busy || state.mode !== "free" || !els.freeTurnWhite.checked) return;
    freeState.turn = "w";
    commitFreeBoard();
  });
  els.freeTurnBlack.addEventListener("change", () => {
    if (state.busy || state.mode !== "free" || !els.freeTurnBlack.checked) return;
    freeState.turn = "b";
    commitFreeBoard();
  });
  els.freeCalculateBtn.addEventListener("click", async () => {
    if (state.busy || state.status !== "playing") return;
    await refreshAnalysisPanels(true);
  });
  els.arrowSourceSelect.addEventListener("change", async () => {
    syncArrowControlsUI();
    renderArrow();
    const count = parseInt(els.arrowCountSelect.value, 10) || 1;
    if (
      els.arrowSourceSelect.value === "personality" &&
      state.mode !== "play" &&
      state.mode !== "review" &&
      !state.busy &&
      state.status === "playing" &&
      state.rankedArrows.length < Math.min(count, Math.max(1, state.legalMoves.length))
    ) {
      await requestEngineMove(true, count > 1);
    }
  });
  els.arrowCountSelect.addEventListener("change", async () => {
    const count = parseInt(els.arrowCountSelect.value, 10) || 1;
    if (state.mode !== "play" && state.mode !== "review" && !state.busy && state.status === "playing") {
      if (els.arrowSourceSelect && els.arrowSourceSelect.value === "personality") {
        if (state.rankedArrows.length >= Math.min(count, Math.max(1, state.legalMoves.length))) {
          renderArrow();
        } else {
          await requestEngineMove(true, count > 1);
        }
      } else if (state.enginePvArrows.length >= count) {
        renderArrow();
      } else {
        await fetchEngineLines(count);
      }
      return;
    }
    renderArrow();
  });
  document.addEventListener("dragover", (ev) => {
    if (state.mode === "free" && freeState.draggingFromSq && !els.board.contains(ev.target)) {
      ev.preventDefault();
    }
  });
  document.addEventListener("drop", (ev) => {
    if (state.mode !== "free" || !freeState.draggingFromSq) return;
    if (els.board.contains(ev.target) || els.freeTrashZone.contains(ev.target)) return;
    ev.preventDefault();
    const fromSq = freeState.draggingFromSq;
    freeState.draggingFromSq = null;
    const f = FILES.indexOf(fromSq[0]);
    const r = parseInt(fromSq[1], 10) - 1;
    if (f >= 0 && r >= 0 && freeState.board[r][f]) {
      freeState.board[r][f] = null;
      commitFreeBoard(null, false);
    }
  });
  els.freeModeMoveBtn.addEventListener("click", () => {
    freeState.selectedTool = null;
    state.selectedSq = null;
    renderFreeBanks();
    renderBoard();
  });
  els.freeModeEraseBtn.addEventListener("click", () => {
    freeState.selectedTool = freeState.selectedTool === "ERASE" ? null : "ERASE";
    state.selectedSq = null;
    renderFreeBanks();
    renderBoard();
  });
  els.freeHintSwitchBtn.addEventListener("click", () => {
    if (state.busy || state.mode !== "free") return;
    freeState.turn = freeState.turn === "w" ? "b" : "w";
    commitFreeBoard();
  });
  els.freeStartBtn.addEventListener("click", () => {
    if (state.busy || state.mode !== "free") return;
    freeState.board = parseBoard(START_FEN);
    freeState.turn = "w";
    commitFreeBoard();
  });
  els.freeClearBtn.addEventListener("click", () => {
    if (state.busy || state.mode !== "free") return;
    freeState.board = parseBoard("4k3/8/8/8/8/8/8/4K3 w - - 0 1");
    freeState.turn = "w";
    commitFreeBoard();
  });
  els.freeTrashZone.addEventListener("dragover", (ev) => {
    ev.preventDefault();
    els.freeTrashZone.classList.add("drag-over");
  });
  els.freeTrashZone.addEventListener("dragleave", () => {
    els.freeTrashZone.classList.remove("drag-over");
  });
  els.freeTrashZone.addEventListener("drop", (ev) => {
    ev.preventDefault();
    els.freeTrashZone.classList.remove("drag-over");
    if (state.mode !== "free") return;
    const payload = ev.dataTransfer.getData("text/plain") || freeState.draggingFromSq || state.selectedSq;
    freeState.draggingFromSq = null;
    if (payload && payload.length === 2 && FILES.includes(payload[0])) {
      const f = FILES.indexOf(payload[0]);
      const r = parseInt(payload[1], 10) - 1;
      if (freeState.board[r][f]) {
        freeState.board[r][f] = null;
        commitFreeBoard();
      }
    }
  });
  els.themeSelect.addEventListener("change", () => applyTheme(els.themeSelect.value));
  els.soundBtn.addEventListener("click", () => {
    state.soundEnabled = !state.soundEnabled;
    updateSoundButton();
    try {
      localStorage.setItem("humanfish_sound", state.soundEnabled ? "1" : "0");
    } catch (_) {}
    if (state.soundEnabled) playTone(320, 440, 0.07, "triangle", 0.1);
  });

  document.getElementById("newGameWhiteBtn").addEventListener("click", () => startNewGame("w"));
  document.getElementById("newGameBlackBtn").addEventListener("click", () => startNewGame("b"));
  document.getElementById("flipBtn").addEventListener("click", () => {
    state.flipped = !state.flipped;
    updateHeaderLabels();
    updateClockUI();
    if (state.mode === "free") renderFreeBanks();
    renderBoard();
  });

  els.resignBtn.addEventListener("click", () => {
    if (state.busy || state.status !== "playing") return;
    stopClockInterval();
    const loserSide = state.mode === "play" ? state.humanColor : state.turn;
    state.endReasonWinner = loserSide === "w" ? "Black" : "White";
    state.status = "resigned";
    state.suggestedMove = null;
    state.selectedSq = null;
    playMoveSound(null, "resigned");
    updateStatus();
    renderBoard();
  });

  els.clockSelect.addEventListener("change", () => {
    resetClocks();
  });

  els.evalGraphWrap.addEventListener("click", (ev) => {
    if (state.busy || state.moves.length === 0) return;
    const rect = els.evalGraphWrap.getBoundingClientRect();
    const frac = Math.max(0, Math.min(1, (ev.clientX - rect.left) / Math.max(1, rect.width)));
    jumpToPly(Math.round(frac * state.moves.length));
  });

  els.navStartBtn.addEventListener("click", () => jumpToPly(0));
  els.navPrevBtn.addEventListener("click", () => stepHistory(-1));
  els.navNextBtn.addEventListener("click", () => stepHistory(1));
  els.navEndBtn.addEventListener("click", () => jumpToPly(state.moves.length));

  els.copyPgnBtn.addEventListener("click", async () => {
    const pgn = buildPgn();
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(pgn);
      }
      const orig = els.copyPgnBtn.textContent;
      els.copyPgnBtn.textContent = "Copied!";
      setTimeout(() => {
        els.copyPgnBtn.textContent = orig;
      }, 1200);
    } catch (_) {}
  });

  els.downloadPgnBtn.addEventListener("click", () => {
    const pgn = buildPgn();
    const blob = new Blob([pgn], { type: "application/x-chess-pgn" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "humanfish-game.pgn";
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  });

  document.addEventListener("keydown", (ev) => {
    const tag = (ev.target && ev.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    if (!els.editorModal.classList.contains("hidden") || !els.promotionModal.classList.contains("hidden")) return;
    if (ev.key === "ArrowLeft") {
      ev.preventDefault();
      stepHistory(-1);
    } else if (ev.key === "ArrowRight") {
      ev.preventDefault();
      stepHistory(1);
    } else if (ev.key === "Home") {
      ev.preventDefault();
      jumpToPly(0);
    } else if (ev.key === "End") {
      ev.preventDefault();
      jumpToPly(state.moves.length);
    } else if (ev.key === "f" || ev.key === "F") {
      state.flipped = !state.flipped;
      updateHeaderLabels();
      updateClockUI();
      if (state.mode === "free") renderFreeBanks();
      renderBoard();
    }
  });

  document.getElementById("undoBtn").addEventListener("click", async () => {
    if (state.busy || state.moves.length === 0) return;
    const popCount =
      state.mode === "analysis"
        ? 1
        : state.turn === state.humanColor && state.moves.length >= 2
          ? 2
          : 1;
    const lastPopped = state.moves[state.moves.length - 1];
    state.moves.splice(-popCount, popCount);
    if (popCount === 1 && lastPopped) {
      queueSlideForUci(lastPopped, true);
    }
    state.lastMove = state.moves.length ? state.moves[state.moves.length - 1] : null;
    state.suggestedMove = null;
    const st = await postJson("/api/state", { fen: state.startFen, moves: state.moves });
    applyState(st);
    if (state.mode === "analysis" && state.status === "playing") {
      await refreshAnalysisPanels(false);
    }
  });

  document.getElementById("askPlayerBtn").addEventListener("click", async () => {
    if (state.busy || state.status !== "playing") return;
    await requestEngineMove(true);
  });

  document.getElementById("engineStepBtn").addEventListener("click", async () => {
    if (state.busy || state.status !== "playing") return;
    await requestEngineMove(false);
  });

  els.playSuggestedBtn.addEventListener("click", async () => {
    if (!state.suggestedMove || state.busy || state.status !== "playing") return;
    const move = state.suggestedMove;
    await playHumanMove(move);
  });

  document.getElementById("loadFenBtn").addEventListener("click", async () => {
    if (state.busy) return;
    const fen = els.fenInput.value.trim();
    if (!fen) return;
    await applyPositionFen(fen, state.mode === "analysis");
  });

  document.getElementById("editBoardBtn").addEventListener("click", openEditor);
  document.getElementById("editorCloseBtn").addEventListener("click", () => {
    els.editorModal.classList.add("hidden");
  });
  document.getElementById("editorStartBtn").addEventListener("click", () => {
    editorState.board = parseBoard(START_FEN);
    els.editorTurnSelect.value = "w";
    els.castleWK.checked = true;
    els.castleWQ.checked = true;
    els.castleBK.checked = true;
    els.castleBQ.checked = true;
    renderEditorBoard();
  });
  document.getElementById("editorClearBtn").addEventListener("click", () => {
    editorState.board = parseBoard("4k3/8/8/8/8/8/8/4K3 w - - 0 1");
    els.castleWK.checked = false;
    els.castleWQ.checked = false;
    els.castleBK.checked = false;
    els.castleBQ.checked = false;
    renderEditorBoard();
  });
  document.getElementById("editorApplyPlayBtn").addEventListener("click", async () => {
    const castling =
      (els.castleWK.checked ? "K" : "") +
      (els.castleWQ.checked ? "Q" : "") +
      (els.castleBK.checked ? "k" : "") +
      (els.castleBQ.checked ? "q" : "");
    const fen = buildFenFromBoard(editorState.board, els.editorTurnSelect.value, castling || "-");
    try {
      await postJson("/api/state", { fen, moves: [] });
      els.editorModal.classList.add("hidden");
      await applyPositionFen(fen, true);
    } catch (err) {
      els.editorError.textContent = err.message;
      els.editorError.classList.remove("hidden");
    }
  });

    const onSettingChange = () => {
    updateHeaderLabels();
    const wantPers = els.arrowSourceSelect && els.arrowSourceSelect.value === "personality";
    const arrowCount = parseInt((els.arrowCountSelect && els.arrowCountSelect.value) || "1", 10) || 1;
    if ((state.mode === "analysis" || state.mode === "free") && (els.autoAskToggle.checked || wantPers) && !state.busy && state.status === "playing") {
      requestEngineMove(true, wantPers && arrowCount > 1);
    }
  };

  const RECOMMENDED_ELOS = {
    GothamChess: 2400,
    MagnusCarlsen: 2850,
    WittyAlien: 2500,
  };

  els.eloSlider.addEventListener("input", () => {
    els.eloLabel.textContent = els.eloSlider.value;
    updateHeaderLabels();
  });
  els.eloSlider.addEventListener("change", onSettingChange);
  els.personalitySelect.addEventListener("change", () => {
    const rec = RECOMMENDED_ELOS[els.personalitySelect.value];
    if (rec) {
      els.eloSlider.value = String(rec);
      els.eloLabel.textContent = String(rec);
    }
    onSettingChange();
  });
  els.humanStyleToggle.addEventListener("change", onSettingChange);
  els.limitStrengthToggle.addEventListener("change", onSettingChange);

  try {
    applyTheme(localStorage.getItem("humanfish_theme") || "wood");
    state.soundEnabled = localStorage.getItem("humanfish_sound") !== "0";
  } catch (_) {
    applyTheme("wood");
  }
  updateSoundButton();
  syncArrowControlsUI();

  startNewGame("w");
})();
