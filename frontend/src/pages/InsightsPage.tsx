import {useState, type FormEvent} from "react";
import {Link} from "react-router-dom";
import {useMutation} from "@tanstack/react-query";
import {ApiError, createInsight, failureMessage, streamInsight, type InsightRequest} from "../api/client.ts";
import {ErrorBanner} from "../components/StatusMessage.tsx";
import InsightResult from "../components/InsightResult.tsx";
import {getAiModel} from "../settings/aiModel.ts";

function insightErrorMessage(error: Error): string {
    const detail = failureMessage(error);
    if (error instanceof ApiError && error.status === 503) {
        return `AI-valmennus ei ole juuri nyt käytettävissä. Tarkista että Ollama on käynnissä ja yritä uudelleen. (${detail})`;
    }
    if (error instanceof ApiError && error.status === 502) {
        return `Malli palautti virheen. Yritä hetken päästä uudelleen. (${detail})`;
    }
    return `Valmennuksen luonti epäonnistui: ${detail}`;
}

function InsightsPage() {
    const [period, setPeriod] = useState("week");
    const [focus, setFocus] = useState("");
    const [refresh, setRefresh] = useState(false);
    const [streaming, setStreaming] = useState(false);
    const [streamText, setStreamText] = useState("");
    const model = getAiModel();

    const insight = useMutation({
        mutationFn: (body: InsightRequest) => {
            if (!streaming) {
                return createInsight(body);
            }
            setStreamText("");
            return streamInsight(body, (text) => setStreamText((previous) => previous + text));
        },
    });

    function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        insight.mutate({
            period: period,
            focus: focus.trim() === "" ? undefined : focus.trim(),
            refresh: refresh,
            model: model ?? undefined,
        });
    }

    return (
        <div>
            <h1>AI-Coach</h1>
            <p>Valmennus sessioistasi, tavoitteistasi ja tilastoistasi valitulta jaksolta.</p>
            <p>Malli: {model ?? "oletus"} (<Link to="/settings">vaihda</Link>)</p>

            <form onSubmit={handleSubmit}>
                <fieldset disabled={insight.isPending}>
                    <label>
                        Jakso
                        <select value={period} onChange={(e) => setPeriod(e.target.value)}>
                            <option value="week">Tämä viikko</option>
                            <option value="month">Tämä kuukausi</option>
                        </select>
                    </label>
                    <label>
                        Painotus (valinnainen)
                        <input type="text" maxLength={100} placeholder="esim. juoksu, palautuminen"
                               value={focus} onChange={(e) => setFocus(e.target.value)} />
                    </label>
                    <label>
                        <input type="checkbox" checked={refresh} onChange={(e) => setRefresh(e.target.checked)} />
                        Hae uusi (älä käytä tallennettua)
                    </label>
                    <label>
                        <input type="checkbox" checked={streaming} onChange={(e) => setStreaming(e.target.checked)} />
                        Näytä vastaus sitä mukaa kun se syntyy
                    </label>
                    <button type="submit">{insight.isPending ? "Luodaan..." : "Luo valmennus"}</button>
                </fieldset>
            </form>

            {insight.isPending && (
                <div className="insight-loading" role="status" aria-busy="true">
                    <span className="spinner" />
                    Malli miettii, tämä voi kestää noin minuutin.
                </div>
            )}
            {insight.isPending && streamText && <pre className="insight-stream">{streamText}</pre>}
            {insight.isError && <ErrorBanner message={insightErrorMessage(insight.error)} />}
            {insight.data && <InsightResult insight={insight.data} />}
        </div>
    );
}

export default InsightsPage;
