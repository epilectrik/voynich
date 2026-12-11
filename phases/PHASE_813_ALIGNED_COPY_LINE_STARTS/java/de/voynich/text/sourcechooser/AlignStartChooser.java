package de.voynich.text.sourcechooser;

import de.voynich.text.GlyphGroup;
import de.voynich.text.StatisticHelper;
import de.voynich.text.util.random.I_RandomNumberGenerator;

import java.util.ArrayList;
import java.util.List;

/**
 * PHASE_813 stress variant; NOT part of the authors' release. Wraps the configured chooser.
 *
 * ONE aligned offer per line start (design audit D4, option b): on the FIRST chooser call for the first word of a line
 * that is not paragraph-initial, with probability pAlign/100 the source groups are the first and second words of the
 * line above (the previously generated line; a one-word line gives [w0, w0]), with an initial gallows removed as the
 * authors' choosers do (ChooserHelper.removeInitialGallow). If that call's source is not used (the driver's length,
 * COMBINE, morph, can-follow or repeat checks reject it), later calls for the same line start go to the wrapped
 * chooser, as do all other words. Repeating the aligned offer on every retry made the driver fall through to forced
 * suggestions after 100 calls (audit D4), which is not copying.
 *
 * The authors' morphing then applies as usual. A copied word is modified, except when a split fails (the word is then
 * kept as it is).
 */
public class AlignStartChooser implements I_SourceGroupChooser {

    private final I_SourceGroupChooser inner;
    private final int pAlign;
    private I_RandomNumberGenerator randomNumberGenerator;
    private int offeredForLine = -1;      // index (generatedLinesList.size()) of the line start already offered
    private boolean lastWasAligned = false;

    public AlignStartChooser(I_SourceGroupChooser inner, int pAlign) {
        this.inner = inner;
        this.pAlign = pAlign;
    }

    /** Called by Config.init() once per seed: also resets the per-run state. */
    @Override
    public void setRandomNumberGenerator(I_RandomNumberGenerator randomNumberGenerator) {
        this.randomNumberGenerator = randomNumberGenerator;
        inner.setRandomNumberGenerator(randomNumberGenerator);
        offeredForLine = -1;
        lastWasAligned = false;
    }

    /** True if the source groups returned by the last call were the aligned ones. */
    public boolean lastWasAligned() {
        return lastWasAligned;
    }

    @Override
    public List<GlyphGroup> chooseSourceGroup(List<List<GlyphGroup>> generatedLinesList,
                                              List<List<GlyphGroup>> paragraphInitialLinesList,
                                              List<GlyphGroup> actualLineList,
                                              StatisticHelper statistics,
                                              boolean isParagraphInitialLine,
                                              boolean isLineInitial,
                                              int initialLineCount) {
        lastWasAligned = false;
        if (isLineInitial && !isParagraphInitialLine && !generatedLinesList.isEmpty()
                && offeredForLine != generatedLinesList.size()) {
            offeredForLine = generatedLinesList.size();
            List<GlyphGroup> above = generatedLinesList.get(generatedLinesList.size() - 1);
            if (!above.isEmpty() && randomNumberGenerator.rand(100) < pAlign) {
                List<GlyphGroup> ret = new ArrayList<>();
                ret.add(above.get(0));
                ret.add(above.size() > 1 ? above.get(1) : above.get(0));
                ChooserHelper.removeInitialGallow(ret);
                lastWasAligned = true;
                return ret;
            }
        }
        return inner.chooseSourceGroup(generatedLinesList, paragraphInitialLinesList, actualLineList, statistics,
                isParagraphInitialLine, isLineInitial, initialLineCount);
    }
}
