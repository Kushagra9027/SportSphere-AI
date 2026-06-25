function TeamCard({ team, selected, onClick }) {
    return (
        <div
            onClick={onClick}
            className={`
      cursor-pointer
      rounded-2xl
      p-5
      text-center
      transition-all
      duration-300

      ${selected
                    ? "bg-yellow-400 text-black scale-105"
                    : "bg-white/10 text-white hover:bg-white/20"
                }
      `}
        >
            <h3 className="font-bold">
                {team}
            </h3>
        </div>
    );
}

export default TeamCard;