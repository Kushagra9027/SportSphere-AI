import axios from "axios";

const api = axios.create({
    baseURL: "http://127.0.0.1:8000"
});
export const sendChatMessage = async (question) => {
    return api.post("/chat/", {
        question
    })
};

export default api;