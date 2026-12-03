import type {Insight} from "../api/client.ts";

function InsightList({title, items}: {title: string; items: string[]}) {
    if (items.length === 0) {
        return null;
    }
    return (
        <section>
        <h3>{title}</h3>
        <ul>
            {items.map((item, index) => (
                <li key={index}>{item}</li>
            ))}
        </ul>
        </section>
    );
}

function InsightResult({insight}: {insight: Insight}) {
    return (
    <div className="insight-result">
        <section>
            <h3>Yhteenveto</h3>
            <p>{insight.summary || "Yhteenvetoa ei palautunut."}</p>
        </section>

        <InsightList title="Vahvuudet" items={insight.strengths} />
        <InsightList title="Suositukset" items={insight.recommendations} />

        {insight.caveats.length > 0 && (
            <section className="insight-caveats">
                <h3>Huomioitavaa</h3>
                <ul>
                    {insight.caveats.map((caveat, index) => (
                        <li key={index}>{caveat}</li>
                    ))}
                </ul>
            </section>
        )}

        {insight.cached && insight.generated_at && (
            <p><small>Tallennettu vastaus ({new Date(insight.generated_at).toLocaleString("fi-FI")})</small></p>
        )}
    </div>
    );
}

export default InsightResult;
