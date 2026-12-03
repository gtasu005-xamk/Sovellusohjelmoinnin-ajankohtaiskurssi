import {useState} from "react";
import {useQuery} from "@tanstack/react-query";
import {failureMessage, listAiModels} from "../api/client.ts";
import {queryKeys} from "../api/queryKeys.ts";
import {ErrorBanner} from "../components/StatusMessage.tsx";
import {clearAiModel, getAiModel, setAiModel} from "../settings/aiModel.ts";

function SettingsPage() {
    const [model, setModel] = useState(getAiModel() ?? "");
    const [saved, setSaved] = useState(false);

    const models = useQuery({
        queryKey: queryKeys.aiModels,
        queryFn: listAiModels,
        retry: false,
    });

    function handleChange(value: string) {
        setModel(value);
        if (value === "") {
            clearAiModel();
        } else {
            setAiModel(value);
        }
        setSaved(true);
    }

    const defaultModel = models.data?.default_model;
    const isCloud = models.data?.provider === "cloud";

    return (
        <div>
            <h1>Asetukset</h1>
            <h2>AI-Coachin malli</h2>

            {models.isPending && <p>Haetaan malleja...</p>}
            {models.isError && (
                <ErrorBanner message={`Malleja ei saatu haettua, onko Ollama käynnissä? (${failureMessage(models.error)})`} />
            )}
            {isCloud && <p>Cloud-provider ei ole käytössä, mallia ei voi valita.</p>}

            {models.data && !isCloud && (
                <label>
                    Malli
                    <select value={model} onChange={(e) => handleChange(e.target.value)}>
                        <option value="">Oletus ({defaultModel})</option>
                        {models.data.models.map((name) => (
                            <option key={name} value={name}>{name}</option>
                        ))}
                        {model !== "" && !models.data.models.includes(model) && (
                            <option value={model}>{model} (ei löydy)</option>
                        )}
                    </select>
                </label>
            )}
            {saved && <p>Tallennettu. Valinta on käytössä AI-Coach-sivulla.</p>}
        </div>
    );
}

export default SettingsPage;
