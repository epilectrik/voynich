package de.voynich.text;

import de.voynich.text.sourcechooser.AlignStartChooser;
import de.voynich.text.util.Config;
import de.voynich.text.util.StringUtil;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;

/**
 * PHASE_813 driver; NOT part of the authors' release. It runs Timm & Schinner's SelfCitationTextGenerator (GitHub
 * TorstenTimm/SelfCitationTextgenerator, commit a6ede220, 2019; classes used unmodified) on a fixed layout read from
 * a file: page breaks, paragraph breaks and the number of words in each line (Currier B's skeleton).
 *
 * Differences from SelfCitationTextGenerator.generateText / generateLine (everything else is called as there):
 *   (1) page and paragraph breaks come from the layout, not from text.lines_per_page and the random paragraph end;
 *       the counters are advanced in the authors' order (newLine, then newPage / newParagraph on a final line, then
 *       generateLine), so linesInPage and linesInParagraph behave as in the original at the layout's breaks;
 *   (2) a line ends when it holds the layout's number of words, not at a character budget; a morph call that returns
 *       more groups than the line has room for keeps the first ones; there is no trimming (tryToTrim needs a
 *       character budget), and paragraph-final lines are not shortened (the layout fixes their length);
 *   (3) the initial seed line (text.initial_line) is remembered as in initStatistics but not written out; counters
 *       are reset with newPage() before layout line 0, which starts a page and a paragraph;
 *   (4) optional stress variant: AlignStartChooser wraps the configured chooser (pAlign > 0);
 *   (5) bookkeeping only (no effect on the text): each line's first-word source is recorded as A (aligned offer
 *       accepted), I (the configured chooser) or F (the driver's forced suggestion after 100 calls), with the number
 *       of chooser calls the line start took; a Throwable in one seed is written as that seed's error row.
 *
 * Usage: java de.voynich.text.SkeletonDriver LAYOUT OUT P_ALIGN SEEDS
 *   LAYOUT  text file, one line per layout line: "page parInitial nWords" (ints; parInitial 1 or 0)
 *   OUT     output, one JSON object per seed: {"seed": s, "lines": [[w, ...], ...], "src": "AIF...", "calls": [n, ...]}
 *           or {"seed": s, "error": "..."}
 *   P_ALIGN 0..100 (0 = the configured chooser alone)
 *   SEEDS   text file, one int seed per line
 * conf.properties is read from the working directory by the authors' Config.
 */
public class SkeletonDriver {

    private final Config config;
    private final List<List<GlyphGroup>> lineArrays = new ArrayList<>();
    private final List<List<GlyphGroup>> paragraphInitialLineArrays = new ArrayList<>();
    private int initialLineCount;
    private char lastSource;              // source of the last line's first word: A, I or F
    private int lastCalls;                // chooser calls taken by the last line's first word

    private SkeletonDriver(Config config) {
        this.config = config;
    }

    public static void main(String[] args) throws Exception {
        List<int[]> layout = new ArrayList<>();
        try (BufferedReader r = Files.newBufferedReader(Paths.get(args[0]), StandardCharsets.UTF_8)) {
            String s;
            while ((s = r.readLine()) != null) {
                s = s.trim();
                if (s.isEmpty() || s.startsWith("#")) {
                    continue;
                }
                String[] p = s.split("\\s+");
                layout.add(new int[]{Integer.parseInt(p[0]), Integer.parseInt(p[1]), Integer.parseInt(p[2])});
            }
        }
        int pAlign = Integer.parseInt(args[2]);
        List<Integer> seeds = new ArrayList<>();
        try (BufferedReader r = Files.newBufferedReader(Paths.get(args[3]), StandardCharsets.UTF_8)) {
            String s;
            while ((s = r.readLine()) != null) {
                if (!s.trim().isEmpty()) {
                    seeds.add(Integer.parseInt(s.trim()));
                }
            }
        }
        Config config = new Config();
        if (pAlign > 0) {
            config.sourceGroupChooser = new AlignStartChooser(config.sourceGroupChooser, pAlign);
        }
        SkeletonDriver d = new SkeletonDriver(config);
        try (BufferedWriter w = Files.newBufferedWriter(Paths.get(args[1]), StandardCharsets.UTF_8)) {
            for (int seed : seeds) {
                String json;
                try {
                    json = d.run(seed, layout);
                } catch (Throwable e) {                 // audit D14 (c): one seed's failure is that seed's row
                    json = "{\"seed\": " + seed + ", \"error\": \"" + esc(e.toString()) + "\"}";
                }
                w.write(json);
                w.newLine();
                w.flush();
            }
        }
    }

    private static String esc(String s) {
        return s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", " ").replace("\r", " ");
    }

    private String run(int seed, List<int[]> layout) {
        // as SelfCitationTextGenerator(): setRandomSeed, then initStatistics (config.init + remember the seed line)
        config.setRandomSeed(seed);
        lineArrays.clear();
        paragraphInitialLineArrays.clear();
        config.init();
        int wordCount = 0;
        for (String line : config.initialLines) {
            String[] textArray = StringUtil.splitAsArray(line, " ");
            wordCount += textArray.length;
            for (String group : textArray) {
                config.statistics.remember(new GlyphGroup(group, GlyphGroup.GENERATE_TYPE.INITIAL));
            }
        }
        if (wordCount < 6) {
            config.statistics.remember(Constants.DAIIN_GLYPH_GROUP);
            config.statistics.remember(Constants.OL_GLYPH_GROUP);
            if (config.currierType == SelfCitationTextGenerator.CURRIER.A) {
                config.statistics.remember(Constants.CHEODY_GLYPH_GROUP);
            } else {
                config.statistics.remember(Constants.CHEDY_GLYPH_GROUP);
            }
        }
        initialLineCount = config.initialLines.length;
        config.statistics.newPage();

        StringBuilder sb = new StringBuilder();
        StringBuilder src = new StringBuilder();
        StringBuilder calls = new StringBuilder();
        sb.append("{\"seed\": ").append(seed).append(", \"lines\": [");
        for (int i = 0; i < layout.size(); i++) {
            int[] L = layout.get(i);
            boolean isParagraphInitial = config.statistics.linesInParagraph == 0;
            if (isParagraphInitial != (L[1] == 1)) {
                throw new IllegalStateException("layout/counter mismatch at layout line " + i);
            }
            config.statistics.newLine();
            boolean pageFinal = i == layout.size() - 1 || layout.get(i + 1)[0] != L[0];
            boolean paragraphFinal = pageFinal || layout.get(i + 1)[1] == 1;
            if (pageFinal) {
                config.statistics.newPage();
            } else if (paragraphFinal) {
                config.statistics.newParagraph();
            }
            List<GlyphGroup> groups = generateLine(isParagraphInitial, L[2]);
            src.append(lastSource);
            if (i > 0) {
                sb.append(", ");
                calls.append(", ");
            }
            calls.append(lastCalls);
            sb.append('[');
            for (int j = 0; j < groups.size(); j++) {
                if (j > 0) {
                    sb.append(", ");
                }
                sb.append('"').append(esc(groups.get(j).glyphGroup)).append('"');
            }
            sb.append(']');
        }
        sb.append("], \"src\": \"").append(src).append("\", \"calls\": [").append(calls).append("]}");
        return sb.toString();
    }

    /** SelfCitationTextGenerator.generateLine with a word target in place of the character budget. */
    private List<GlyphGroup> generateLine(boolean isParagraphInitial, int target) {
        boolean isLineInitial = true;
        int count = 0;
        List<GlyphGroup> glyphGroupList = new ArrayList<>();
        List<GlyphGroup> lastSourceGroups = null;          // never reassigned, as in the original
        GlyphGroup lastGeneratedGroup = null;
        int startCalls = 0;
        lastSource = '?';
        while (glyphGroupList.size() < target) {
            count++;
            if (isLineInitial) {
                startCalls++;
            }
            List<GlyphGroup> sourceGroups = config.sourceGroupChooser.chooseSourceGroup(lineArrays,
                    paragraphInitialLineArrays, glyphGroupList, config.statistics, isParagraphInitial, isLineInitial,
                    initialLineCount);
            boolean aligned = config.sourceGroupChooser instanceof AlignStartChooser
                    && ((AlignStartChooser) config.sourceGroupChooser).lastWasAligned();
            boolean forced = false;

            boolean useSourceGroups = false;
            if (sourceGroups.get(0).getTokenCount() > 5) {
                int rand = config.randomNumberGenerator.rand(4);
                if (sourceGroups.get(0).length() < 4 + rand) {
                    useSourceGroups = true;
                }
            } else {
                useSourceGroups = true;
            }
            if (useSourceGroups && lastSourceGroups != null && lastSourceGroups.get(0).equals(sourceGroups.get(0))) {
                useSourceGroups = false;
            }
            if (Config.methodCombinedGroupsDismissAsSourceProbability > 0) {
                if (useSourceGroups && sourceGroups.get(0).generateType == GlyphGroup.GENERATE_TYPE.COMBINE) {
                    if (sourceGroups.get(1).generateType == GlyphGroup.GENERATE_TYPE.COMBINE) {
                        useSourceGroups = false;
                    } else {
                        int rand = config.randomNumberGenerator.rand(100);
                        if (rand < Config.methodCombinedGroupsDismissAsSourceProbability) {
                            useSourceGroups = false;
                        }
                    }
                }
            }

            boolean forceUsage = false;
            if ((!useSourceGroups && count > 100) || count > 105) {
                sourceGroups = config.statistics.suggestGroupsForce(count - 100);
                forced = true;
                useSourceGroups = true;
                if (count > 110) {
                    forceUsage = true;
                }
            }
            if (count > 130) {
                throw new IllegalStateException("ERROR! source=" + sourceGroups.get(0) + " isParagraphInitial="
                        + isParagraphInitial + " isLineInitial=" + isLineInitial + " size()=" + glyphGroupList.size());
            }

            if (useSourceGroups) {
                List<GlyphGroup> morphedGroups = config.groupMorpher.morphGroup(sourceGroups, lastGeneratedGroup,
                        isParagraphInitial, isLineInitial);
                if (morphedGroups.size() > 0) {
                    GlyphGroup firstGroup = morphedGroups.get(0);
                    boolean useMorphedGroups = config.canFollow.hasValidStartGlyph(firstGroup);
                    boolean equalLastGroup = glyphGroupList.size() > 0
                            && (firstGroup.equals(glyphGroupList.get(glyphGroupList.size() - 1)));
                    if (equalLastGroup) {
                        int rand = config.randomNumberGenerator.rand(100);
                        useMorphedGroups = rand < 50;
                    } else {
                        boolean isTypeI = firstGroup.isTypeI();
                        boolean isTypeDy = firstGroup.isTypeDy();
                        boolean isTypeOl = firstGroup.isTypeOl();
                        if (isTypeI && config.statistics.repeatedTokensI > config.maxRepeatCount) {
                            useMorphedGroups = false;
                        }
                        if (isTypeDy && config.statistics.repeatedTokensDy > config.maxRepeatCount) {
                            useMorphedGroups = false;
                        }
                        if (isTypeOl && config.statistics.repeatedTokensOl > config.maxRepeatCount) {
                            useMorphedGroups = false;
                        }
                        if (!isTypeI && !isTypeDy && !isTypeOl
                                && config.statistics.repeatedTokensUnknown > config.maxRepeatCount) {
                            useMorphedGroups = false;
                        }
                    }
                    if (useMorphedGroups || forceUsage) {
                        count = 0;
                        for (int i = 0; i < morphedGroups.size() && glyphGroupList.size() < target; i++) {
                            GlyphGroup morphedGroup = morphedGroups.get(i);
                            if (i == 0 && isLineInitial) {
                                isLineInitial = false;
                                lastSource = forced ? 'F' : aligned ? 'A' : 'I';
                                lastCalls = startCalls;
                            }
                            glyphGroupList.add(morphedGroup);
                            config.statistics.remember(morphedGroup);
                            lastGeneratedGroup = morphedGroup;
                        }
                    }
                }
            }
        }
        lineArrays.add(glyphGroupList);
        if (isParagraphInitial) {
            paragraphInitialLineArrays.add(glyphGroupList);
        }
        return glyphGroupList;
    }
}
