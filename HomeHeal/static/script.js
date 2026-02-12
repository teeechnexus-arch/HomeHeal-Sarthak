function sendMessage() {
    const message = document.getElementById("symptom").value;

    fetch("/chat", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message: message})
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("chatResponse").innerHTML =
            "<strong>AI Suggestion:</strong><br>" + data.response;
    });
}

function uploadFile() {
    const fileInput = document.getElementById("fileInput");
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    fetch("/upload", {
        method: "POST",
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("fileResult").innerHTML =
            "<strong>Extracted Text:</strong><br>" + data.extracted_text;
    });
}

function setReminder() {
    const medicine = document.getElementById("medicineName").value;
    const time = document.getElementById("medicineTime").value;

    alert("Reminder set for " + medicine + " at " + time);
}
